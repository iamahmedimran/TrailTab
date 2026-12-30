#!/usr/bin/env python3
"""Build the self-contained WebView APK without an Android SDK."""
import base64, struct as S, hashlib as H, zlib, zipfile, subprocess, pathlib, tempfile, sys, os
from release_config import APP_ID, VERSION_NAME, VERSION_CODE, MIN_SDK, TARGET_SDK
P=pathlib.Path(__file__).resolve().parent
def get_signing_material():
 key=pathlib.Path(os.environ.get('TRAILTAB_SIGNING_KEY', P/'.local-signing/signing-key.pem')).resolve()
 cert=pathlib.Path(os.environ.get('TRAILTAB_SIGNING_CERT', P/'.local-signing/signing-cert.pem')).resolve()
 if not key.is_file() or not cert.is_file():
  raise SystemExit('Signing material missing. Run scripts/create_dev_key.py for local testing, or supply your existing release key and certificate using environment variables.')
 pub1=subprocess.check_output(['openssl','pkey','-in',str(key),'-pubout'])
 pub2=subprocess.check_output(['openssl','x509','-in',str(cert),'-pubkey','-noout'])
 if pub1.strip()!=pub2.strip(): raise SystemExit('Signing key and certificate do not match.')
 return key,cert
def u16(v):return S.pack('<H',v)
def u32(v):return S.pack('<I',v)
def u64(v):return S.pack('<Q',v)
def pack(*v):return S.pack('<'+'I'*len(v),*v)
def lp(v):return u32(len(v))+v
def leb(v):
 b=bytearray()
 while v>=128:b.append((v&127)|128);v>>=7
 b.append(v);return bytes(b)
def align(b,n=4):
 while len(b)%n:b.append(0)
# The Android shell is Java in android/src. Its compiled classes.dex is kept in the repository so that building the app needs no Android SDK.
def java_sources():return sorted((P/'android/src').rglob('*.java'))
def source_hash():return H.sha256(b''.join(p.name.encode()+p.read_bytes().replace(b'\r\n',b'\n') for p in java_sources())).hexdigest()
def make_dex():
 if (P/'android/classes.dex.src.sha256').read_text().strip()!=source_hash():raise SystemExit('android/src has changed. Run scripts/build_dex.py to rebuild android/classes.dex.')
 return (P/'android/classes.dex').read_bytes()
# Binary AndroidManifest XML, with framework attribute resource-map entries.
def manifest():
 uri='http://schemas.android.com/apk/res/android'
 attrs={'label':0x01010001,'icon':0x01010002,'name':0x01010003,'exported':0x01010010,'authorities':0x01010018,'grantUriPermissions':0x0101001b,'configChanges':0x0101001f,'minSdkVersion':0x0101020c,'targetSdkVersion':0x01010270,'versionCode':0x0101021b,'windowSoftInputMode':0x0101022b,'versionName':0x0101021c,'allowBackup':0x01010280,'usesCleartextTraffic':0x010104ec,'enableOnBackInvokedCallback':0x0101066c}
 ss=list(attrs)+['android',uri,'manifest','package',APP_ID,VERSION_NAME,'uses-sdk','application','TrailTab','activity','com.trailtab.app.MainActivity','provider','com.trailtab.app.PhotoProvider','com.trailtab.app.photos','intent-filter','action','android.intent.action.MAIN','category','android.intent.category.LAUNCHER']
 idx={s:i for i,s in enumerate(ss)};nil=0xffffffff
 def ix(s):return nil if s is None else idx[s]
 def chunk(t,hs,body):return S.pack('<HHI',t,hs,8+len(body))+body
 data=b'';offs=[]
 for s in ss:
  a=s.encode('utf-8');offs.append(len(data));data+=bytes([len(s),len(a)])+a+b'\0'
 data+=b'\0'*(-len(data)%4)
 sp=chunk(1,28,pack(len(ss),0,0x100,28+4*len(ss),0)+b''.join(u32(x)for x in offs)+data)
 rm=chunk(0x180,8,b''.join(u32(x) for x in attrs.values()))
 def node(t,body):return chunk(t,16,pack(1,nil)+body)
 def ns(t):return node(t,pack(ix('android'),ix(uri)))
 def att(name,typ,val,ns=uri):
  return pack(ix(ns),ix(name),ix(val) if typ==3 else nil)+S.pack('<HBBI',8,0,typ,ix(val) if typ==3 else val)
 def st(tag,aa=[]):return node(0x102,pack(nil,ix(tag))+S.pack('<HHHHHH',20,20,len(aa),0,0,0)+b''.join(aa))
 def en(tag):return node(0x103,pack(nil,ix(tag)))
 body=sp+rm+ns(0x100)+st('manifest',[att('package',3,APP_ID,None),att('versionCode',16,VERSION_CODE),att('versionName',3,VERSION_NAME)])+st('uses-sdk',[att('minSdkVersion',16,MIN_SDK),att('targetSdkVersion',16,TARGET_SDK)])+en('uses-sdk')+st('application',[att('label',3,'TrailTab'),att('icon',1,0x7f010000),att('allowBackup',18,0),att('usesCleartextTraffic',18,0),att('enableOnBackInvokedCallback',18,0)])+st('activity',[att('name',3,'com.trailtab.app.MainActivity'),att('exported',18,0xffffffff),att('configChanges',17,0x1ff0),att('windowSoftInputMode',17,0x10)])+st('intent-filter')+st('action',[att('name',3,'android.intent.action.MAIN')])+en('action')+st('category',[att('name',3,'android.intent.category.LAUNCHER')])+en('category')+en('intent-filter')+en('activity')+st('provider',[att('name',3,'com.trailtab.app.PhotoProvider'),att('exported',18,0),att('authorities',3,'com.trailtab.app.photos'),att('grantUriPermissions',18,0xffffffff)])+en('provider')+en('application')+en('manifest')+ns(0x101)
 return chunk(3,8,body)
def resource_table():
 def ch(t,hs,body):return S.pack('<HHI',t,hs,len(body)+8)+body
 def sp(strings):
  data=b'';offs=[]
  for q in strings:
   v=q.encode();offs.append(len(data));data+=bytes([len(q),len(v)])+v+b'\0'
  data+=b'\0'*(-len(data)%4)
  return ch(1,28,pack(len(strings),0,0x100,28+4*len(strings),0)+b''.join(u32(x) for x in offs)+data)
 glob=sp(['res/drawable/trailtab_logo.png']);ts=sp(['drawable']);ks=sp(['trailtab_logo'])
 spec=ch(0x202,16,S.pack('<BBHI',1,0,0,1)+u32(0x40000000))
 cfg=u32(64)+bytes(60);hdrsize=20+len(cfg)
 typ=ch(0x201,hdrsize,S.pack('<BBHII',1,0,0,1,hdrsize+4)+cfg+u32(0)+S.pack('<HHI',8,0,0)+S.pack('<HBBI',8,0,3,0))
 name=APP_ID.encode('utf-16le').ljust(256,b'\0')
 pkg=ch(0x200,288,u32(0x7f)+name+pack(288,1,288+len(ts),1,0)+ts+ks+spec+typ)
 return ch(2,12,u32(1)+glob+pkg)
# APK Signature Scheme v2, RSA PKCS#1 v1.5 SHA-256, content digests per 1 MiB.
def sign_v2(apk,key,cert):
 e=apk.rfind(b'PK\x05\x06');assert e>=0;cd=S.unpack_from('<I',apk,e+16)[0];sections=[apk[:cd],apk[cd:e],apk[e:]]
 parts=[]
 for sec in sections:
  for offset in range(0,len(sec),1048576):
   a=sec[offset:offset+1048576];parts.append(H.sha256(b'\xa5'+u32(len(a))+a).digest())
 digest=H.sha256(b'\x5a'+u32(len(parts))+b''.join(parts)).digest()
 alg=0x0103;certder=subprocess.check_output(['openssl','x509','-in',str(cert),'-outform','DER'])
 pubpem=subprocess.check_output(['openssl','x509','-in',str(cert),'-pubkey','-noout'])
 pubder=subprocess.check_output(['openssl','pkey','-pubin','-outform','DER'],input=pubpem)
 sd=lp(lp(u32(alg)+lp(digest)))+lp(lp(certder))+lp(b'')
 sig=subprocess.check_output(['openssl','dgst','-sha256','-sign',str(key)],input=sd)
 signer=lp(sd)+lp(lp(u32(alg)+lp(sig)))+lp(pubder)
 value=lp(lp(signer))
 pair=u64(4+len(value))+u32(0x7109871a)+value
 size=len(pair)+24
 block=u64(size)+pair+u64(size)+b'APK Sig Block 42'
 eocd=bytearray(apk[e:]);S.pack_into('<I',eocd,16,cd+len(block))
 return apk[:cd]+block+apk[cd:e]+eocd
# JAR signature (v1), the only format Android 5 and 6 know. Must be added before the v2 block.
def sign_v1(path,key,cert):
 b64=lambda b:base64.b64encode(b).decode()
 with zipfile.ZipFile(path) as z:files=[(n,z.read(n)) for n in z.namelist()]
 entries=[('Name: '+n+'\r\nSHA-256-Digest: '+b64(H.sha256(d).digest())+'\r\n\r\n').encode() for n,d in files]
 head=b'Manifest-Version: 1.0\r\nCreated-By: TrailTab build\r\n\r\n';mf=head+b''.join(entries)
 sf=('Signature-Version: 1.0\r\nSHA-256-Digest-Manifest: '+b64(H.sha256(mf).digest())+'\r\nX-Android-APK-Signed: 2\r\n\r\n').encode()
 for (n,d),e in zip(files,entries):sf+=('Name: '+n+'\r\nSHA-256-Digest: '+b64(H.sha256(e).digest())+'\r\n\r\n').encode()
 rsa=subprocess.run(['openssl','cms','-sign','-binary','-noattr','-md','sha256','-signer',str(cert),'-inkey',str(key),'-outform','DER'],input=sf,stdout=subprocess.PIPE,check=True).stdout
 with zipfile.ZipFile(path,'a',zipfile.ZIP_DEFLATED) as z:
  for n,d in (('META-INF/MANIFEST.MF',mf),('META-INF/CERT.SF',sf),('META-INF/CERT.RSA',rsa)):z.writestr(n,d)
def main():
 out=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else P/'dist/TrailTab.apk').resolve()
 out.parent.mkdir(parents=True,exist_ok=True)
 with tempfile.TemporaryDirectory() as tmp:
  tmp=pathlib.Path(tmp);key,cert=get_signing_material()
  a=tmp/'unsigned.apk'
  with zipfile.ZipFile(a,'w',zipfile.ZIP_DEFLATED) as z:
   z.writestr('AndroidManifest.xml',manifest());z.writestr('classes.dex',make_dex());z.write(P/'assets/index.html','assets/index.html');info=zipfile.ZipInfo('resources.arsc');info.compress_type=zipfile.ZIP_STORED;pad=(-(z.fp.tell()+30+len(info.filename)+4))%4;info.extra=S.pack('<HH',0xa11e,pad)+bytes(pad);z.writestr(info,resource_table());z.write(P/'assets/logo.png','res/drawable/trailtab_logo.png')
  # API 24+ supports APK Signature Scheme v2; the legacy JAR signature is only needed below 24.
  if MIN_SDK < 24: sign_v1(a,key,cert)
  out.write_bytes(sign_v2(a.read_bytes(),key,cert))
 print(out)
if __name__=='__main__':main()
