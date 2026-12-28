#!/usr/bin/env python3
"""Build the self-contained WebView APK without an Android SDK."""
import struct as S, hashlib as H, zlib, zipfile, subprocess, pathlib, tempfile, sys, os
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
# DEX 035: tiny activity subclass, Android framework APIs only.
A='Landroid/app/Activity;'; M='Lcom/trailtab/app/MainActivity;'; B='Landroid/os/Bundle;'; W='Landroid/webkit/WebView;'; C='Landroid/content/Context;'; T='Landroid/webkit/WebSettings;'; V='Landroid/view/View;'; STR='Ljava/lang/String;'
WIN='Landroid/view/Window;'; CH='Landroid/webkit/WebChromeClient;'; F='Landroid/widget/FrameLayout;'
I='Landroid/content/Intent;'; R='Landroid/content/ContentResolver;'; U='Landroid/net/Uri;'; O='Ljava/io/OutputStream;'; BA='[B'; B64='Landroid/util/Base64;'; JS='Landroid/webkit/JavascriptInterface;'; TO='Landroid/widget/Toast;'; CS='Ljava/lang/CharSequence;'
fields=[(M,'pendingPdf',BA),(M,'webView',W)]
extra_strings=['androidBack()','TrailTabNative','android.intent.action.CREATE_DOCUMENT','android.intent.category.OPENABLE','application/pdf','android.intent.extra.TITLE','Receipt saved','Unable to save receipt. Please try again.']
methods=[
(A,'finish','V',()),(M,'exitApp','V',()),(M,'onBackPressed','V',()),(W,'evaluateJavascript','V',(STR,'Landroid/webkit/ValueCallback;')),(A,'<init>','V',()),(M,'<init>','V',()),(A,'onCreate','V',(B,)),(M,'onCreate','V',(B,)),
(A,'requestWindowFeature','Z',('I',)),(W,'<init>','V',(C,)),(W,'getSettings',T,()),
(T,'setJavaScriptEnabled','V',('Z',)),(T,'setDomStorageEnabled','V',('Z',)),
(T,'setAllowFileAccess','V',('Z',)),(T,'setAllowContentAccess','V',('Z',)),(T,'setAllowFileAccessFromFileURLs','V',('Z',)),(T,'setAllowUniversalAccessFromFileURLs','V',('Z',)),(T,'setBlockNetworkLoads','V',('Z',)),
(F,'<init>','V',(C,)),(V,'setFitsSystemWindows','V',('Z',)),(V,'setBackgroundColor','V',('I',)),(F,'addView','V',(V,)),
(W,'addJavascriptInterface','V',('Ljava/lang/Object;',STR)),
(M,'saveReceipt','V',(STR,STR)),(M,'onActivityResult','V',('I','I',I)),(A,'onActivityResult','V',('I','I',I)),
(B64,'decode',BA,(STR,'I')),(I,'<init>','V',(STR,)),(I,'addCategory',I,(STR,)),(I,'setType',I,(STR,)),(I,'putExtra',I,(STR,STR)),
(A,'startActivityForResult','V',(I,'I')),(I,'getData',U,()),(A,'getContentResolver',R,()),(R,'openOutputStream',O,(U,)),
(O,'write','V',(BA,)),(O,'close','V',()),(TO,'makeText',TO,(C,CS,'I')),(TO,'show','V',()),
(A,'setContentView','V',(V,)),(W,'loadUrl','V',(STR,)),
(CH,'<init>','V',()),(W,'setWebChromeClient','V',(CH,)),(A,'getWindow',WIN,()),(WIN,'setStatusBarColor','V',('I',)),(WIN,'setNavigationBarColor','V',('I',)),
]
url='file:///android_asset/index.html'
def short(r,ps):return ''.join('L' if x.startswith('L') or x.startswith('[') else x for x in (r,*ps))
types=sorted({x for c,n,r,ps in methods for x in (c,r,*ps)}|{JS}|{x for c,n,t in fields for x in (c,t)})
strings=sorted(set(types)|{n for c,n,r,ps in methods}|{short(r,ps) for c,n,r,ps in methods}|{url}|set(extra_strings)|{n for c,n,t in fields})
si={x:i for i,x in enumerate(strings)};ti={x:i for i,x in enumerate(types)}
protos=sorted({(r,ps) for c,n,r,ps in methods},key=lambda p:(ti[p[0]],tuple(ti[x] for x in p[1])))
pi={p:i for i,p in enumerate(protos)}
methods.sort(key=lambda m:(ti[m[0]],si[m[1]],pi[(m[2],m[3])]))
mi={m:i for i,m in enumerate(methods)}; fi={f:i for i,f in enumerate(fields)}
def inv(op,m,*regs):
 v=list(regs)+[0]*(5-len(regs))
 return [op|(len(regs)<<12)|(v[4]<<8),mi[m],v[0]|v[1]<<4|v[2]<<8|v[3]<<12]
def ins_method(c,n,r,*p):return (c,n,r,tuple(p))
def make_dex():
 ns,nt,np,nm=len(strings),len(types),len(protos),len(methods)
 so=112;to=so+4*ns;po=to+4*nt;fo=po+12*np;mo=fo+8*len(fields);co=mo+8*nm;do=co+32
 b=bytearray(do);maps=[(0x0000,1,0),(0x0001,ns,so),(0x0002,nt,to),(0x0003,np,po),(0x0004,len(fields),fo),(0x0005,nm,mo),(0x0006,1,co)]
 sl=[]
 for s in strings:
  sl.append(len(b));b+=leb(len(s))+s.encode()+b'\0'
 maps.append((0x2002,ns,sl[0]));align(b)
 plist={}
 for _,ps in protos:
  if ps and ps not in plist:
   align(b);plist[ps]=len(b);b+=u32(len(ps))+b''.join(u16(ti[x]) for x in ps)
 if plist:maps.append((0x1001,len(plist),min(plist.values())))
 def code(ins,regs,inputs,outs,catch=None):
  align(b);off=len(b);b.extend(S.pack('<HHHHII',regs,inputs,outs,1 if catch else 0,0,len(ins)));b.extend(b''.join(u16(x) for x in ins))
  if catch:
   start,stop,handler=catch
   if len(ins)%2:b.extend(b'\0\0')
   b.extend(S.pack('<IHH',start,stop-start,1));b.extend(leb(1)+b'\0'+leb(handler))
  return off
 ctor=code(inv(0x70,ins_method(A,'<init>','V'),0)+[0x000e],1,1,1)
 i=inv(0x6f,ins_method(A,'onCreate','V',B),3,4)
 i += [0x1212] # const/4 v2, #1
 i += inv(0x6e,ins_method(A,'requestWindowFeature','Z','I'),3,2)
 i += inv(0x6e,ins_method(A,'getWindow',WIN),3)+[0x000c] # move-result-object v0
 i += [0x0114,0x3943,0xff17] # const v1, 0xff173943
 i += inv(0x6e,ins_method(WIN,'setStatusBarColor','V','I'),0,1)
 i += [0x0114,0xffff,0xffff]
 i += inv(0x6e,ins_method(WIN,'setNavigationBarColor','V','I'),0,1)
 i += [0x0022,ti[W]]+inv(0x70,ins_method(W,'<init>','V',C),0,3)
 i += [0x305b,fi[(M,'webView',W)]]
 i += [0x0122,ti[CH]]+inv(0x70,ins_method(CH,'<init>','V'),1)+inv(0x6e,ins_method(W,'setWebChromeClient','V',CH),0,1)
 i += inv(0x6e,ins_method(W,'getSettings',T),0)+[0x010c,0x1212]
 i += inv(0x6e,ins_method(T,'setJavaScriptEnabled','V','Z'),1,2)
 i += inv(0x6e,ins_method(T,'setDomStorageEnabled','V','Z'),1,2)
 i += inv(0x6e,ins_method(T,'setBlockNetworkLoads','V','Z'),1,2)
 i += [0x0212] # const/4 v2, 0
 for name in ('setAllowFileAccess','setAllowContentAccess','setAllowFileAccessFromFileURLs','setAllowUniversalAccessFromFileURLs'):
  i += inv(0x6e,ins_method(T,name,'V','Z'),1,2)
 i += [0x0122,ti[F]]+inv(0x70,ins_method(F,'<init>','V',C),1,3)
 i += [0x0214,0x3943,0xff17]+inv(0x6e,ins_method(V,'setBackgroundColor','V','I'),1,2)
 i += [0x1212]+inv(0x6e,ins_method(V,'setFitsSystemWindows','V','Z'),1,2)
 i += inv(0x6e,ins_method(F,'addView','V',V),1,0)
 i += inv(0x6e,ins_method(A,'setContentView','V',V),3,1)
 i += [0x011a,si['TrailTabNative']]+inv(0x6e,ins_method(W,'addJavascriptInterface','V','Ljava/lang/Object;',STR),0,3,1)
 i += [0x011a,si[url]]+inv(0x6e,ins_method(W,'loadUrl','V',STR),0,1)+[0x000e]
 on=code(i,5,2,3)
 # public @JavascriptInterface saveReceipt(filename, base64): decode, launch Android's Save As chooser.
 # Registers v0..v3 local, v4=this, v5=filename, v6=base64.
 x=[0x0012]+inv(0x71,ins_method(B64,'decode',BA,STR,'I'),6,0)+[0x010c,0x415b,fi[(M,'pendingPdf',BA)]]
 x += [0x0022,ti[I],0x011a,si['android.intent.action.CREATE_DOCUMENT']]+inv(0x70,ins_method(I,'<init>','V',STR),0,1)
 x += [0x011a,si['android.intent.category.OPENABLE']]+inv(0x6e,ins_method(I,'addCategory',I,STR),0,1)
 x += [0x011a,si['application/pdf']]+inv(0x6e,ins_method(I,'setType',I,STR),0,1)
 x += [0x011a,si['android.intent.extra.TITLE']]+inv(0x6e,ins_method(I,'putExtra',I,STR,STR),0,1,5)
 x += [0x0113,7001]+inv(0x6e,ins_method(A,'startActivityForResult','V',I,'I'),4,0,1)+[0x000e]
 save=code(x,7,3,3)
 # protected onActivityResult(request, result, intent): write bytes to user's chosen URI.
 # v0..v3 local, v4=this v5=request v6=result v7=data.
 x=inv(0x6f,ins_method(A,'onActivityResult','V','I','I',I),4,5,6,7)
 x += [0x0013,7001];branches=[]
 def br(op):
  branches.append(len(x));x.extend([op,0])
 br(0x5033) # if-ne v0,v5
 x += [0xf012];br(0x6033) # if-ne v0,v6 (RESULT_OK=-1)
 br(0x0738) # if-eqz v7
 x += [0x4054,fi[(M,'pendingPdf',BA)]];br(0x0038) # if-eqz v0
 start=len(x)
 x += inv(0x6e,ins_method(I,'getData',U),7)+[0x010c];br(0x0138)
 x += inv(0x6e,ins_method(A,'getContentResolver',R),4)+[0x020c]
 x += inv(0x6e,ins_method(R,'openOutputStream',O,U),2,1)+[0x020c];br(0x0238)
 x += inv(0x6e,ins_method(O,'write','V',BA),2,0)+inv(0x6e,ins_method(O,'close','V'),2)
 stop=len(x)
 def toast_code(msg):
  return [0x011a,si[msg],0x0212]+inv(0x71,ins_method(TO,'makeText',TO,C,CS,'I'),4,1,2)+[0x010c]+inv(0x6e,ins_method(TO,'show','V'),1)
 x += toast_code('Receipt saved')
 # clear pending bytes and return
 end=len(x);x += [0x0012,0x405b,fi[(M,'pendingPdf',BA)],0x000e]
 handler=len(x);x += [0x000d]+toast_code('Unable to save receipt. Please try again.')+[0x0012,0x405b,fi[(M,'pendingPdf',BA)],0x000e]
 for pos in branches:x[pos+1]=(end-pos)&0xffff
 result=code(x,8,4,4,(start,stop,handler))
 back=code([0x3054,fi[(M,'webView',W)],0x011a,si['androidBack()'],0x0212]+inv(0x6e,ins_method(W,'evaluateJavascript','V',STR,'Landroid/webkit/ValueCallback;'),0,1,2)+[0x000e],4,1,3)
 exitcode=code(inv(0x6e,ins_method(A,'finish','V'),0)+[0x000e],1,1,1)
 maps.append((0x2001,6,ctor))
 # Runtime method annotation: @android.webkit.JavascriptInterface
 an=len(b);b+=b'\x01'+leb(ti[JS])+leb(0);maps.append((0x2004,1,an));align(b)
 aset=len(b);b+=pack(1,an);maps.append((0x1003,1,aset))
 adir=len(b);b+=pack(0,0,2,0)+b''.join(pack(mid,aset) for mid in sorted([mi[ins_method(M,'saveReceipt','V',STR,STR)],mi[ins_method(M,'exitApp','V')]]));maps.append((0x2006,1,adir))
 cd=len(b);b+=bytes([0,2,1,5])+leb(0)+leb(2)+leb(1)+leb(2)+leb(mi[ins_method(M,'<init>','V')])+leb(0x10001)+leb(ctor)
 vm=sorted([(mi[ins_method(M,'onBackPressed','V')],1,back),(mi[ins_method(M,'exitApp','V')],1,exitcode),(mi[ins_method(M,'onCreate','V',B)],4,on),(mi[ins_method(M,'onActivityResult','V','I','I',I)],4,result),(mi[ins_method(M,'saveReceipt','V',STR,STR)],1,save)])
 prev=0
 for mid,flags,off in vm:b+=leb(mid-prev)+leb(flags)+leb(off);prev=mid
 maps.append((0x2000,1,cd));align(b);mapoff=len(b);maps.append((0x1000,1,mapoff));maps.sort(key=lambda m:m[2])
 b+=u32(len(maps))+b''.join(S.pack('<HHII',typ,0,num,off) for typ,num,off in maps)
 for j,off in enumerate(sl):b[so+j*4:so+j*4+4]=u32(off)
 for j,x in enumerate(types):b[to+j*4:to+j*4+4]=u32(si[x])
 for j,(r,ps) in enumerate(protos):b[po+j*12:po+j*12+12]=pack(si[short(r,ps)],ti[r],plist.get(ps,0))
 for j,(c,n,t) in enumerate(fields):b[fo+j*8:fo+j*8+8]=S.pack('<HHI',ti[c],ti[t],si[n])
 for j,(c,n,r,ps) in enumerate(methods):b[mo+j*8:mo+j*8+8]=S.pack('<HHI',ti[c],pi[(r,ps)],si[n])
 b[co:co+32]=pack(ti[M],1,ti[A],0,0xffffffff,adir,cd,0)
 b[:8]=b'dex\n035\0';b[32:112]=pack(len(b),112,0x12345678,0,0,mapoff,ns,so,nt,to,np,po,len(fields),fo,nm,mo,1,co,len(b)-do,do)
 b[12:32]=H.sha1(b[32:]).digest();b[8:12]=u32(zlib.adler32(b[12:])&0xffffffff)
 return bytes(b)
# Binary AndroidManifest XML, with framework attribute resource-map entries.
def manifest():
 uri='http://schemas.android.com/apk/res/android'
 attrs={'label':0x01010001,'icon':0x01010002,'name':0x01010003,'exported':0x01010010,'configChanges':0x0101001f,'minSdkVersion':0x0101020c,'targetSdkVersion':0x01010270,'versionCode':0x0101021b,'versionName':0x0101021c,'allowBackup':0x01010280,'usesCleartextTraffic':0x010104ec,'enableOnBackInvokedCallback':0x0101066c}
 ss=list(attrs)+['android',uri,'manifest','package','com.trailtab.app','1.10','uses-sdk','application','TrailTab','activity','com.trailtab.app.MainActivity','intent-filter','action','android.intent.action.MAIN','category','android.intent.category.LAUNCHER']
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
 body=sp+rm+ns(0x100)+st('manifest',[att('package',3,'com.trailtab.app',None),att('versionCode',16,11),att('versionName',3,'1.10')])+st('uses-sdk',[att('minSdkVersion',16,23),att('targetSdkVersion',16,36)])+en('uses-sdk')+st('application',[att('label',3,'TrailTab'),att('icon',1,0x7f010000),att('allowBackup',18,0),att('usesCleartextTraffic',18,0),att('enableOnBackInvokedCallback',18,0)])+st('activity',[att('name',3,'com.trailtab.app.MainActivity'),att('exported',18,0xffffffff),att('configChanges',17,0x480)])+st('intent-filter')+st('action',[att('name',3,'android.intent.action.MAIN')])+en('action')+st('category',[att('name',3,'android.intent.category.LAUNCHER')])+en('category')+en('intent-filter')+en('activity')+en('application')+en('manifest')+ns(0x101)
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
 name='com.trailtab.app'.encode('utf-16le').ljust(256,b'\0')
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
def main():
 out=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else P/'dist/TrailTab.apk').resolve()
 out.parent.mkdir(parents=True,exist_ok=True)
 with tempfile.TemporaryDirectory() as tmp:
  tmp=pathlib.Path(tmp);key,cert=get_signing_material()
  a=tmp/'unsigned.apk'
  with zipfile.ZipFile(a,'w',zipfile.ZIP_DEFLATED) as z:
   z.writestr('AndroidManifest.xml',manifest());z.writestr('classes.dex',make_dex());z.write(P/'assets/index.html','assets/index.html');info=zipfile.ZipInfo('resources.arsc');info.compress_type=zipfile.ZIP_STORED;pad=(-(z.fp.tell()+30+len(info.filename)+4))%4;info.extra=S.pack('<HH',0xa11e,pad)+bytes(pad);z.writestr(info,resource_table());z.write(P/'assets/logo.png','res/drawable/trailtab_logo.png')
  out.write_bytes(sign_v2(a.read_bytes(),key,cert))
 print(out)
if __name__=='__main__':main()
