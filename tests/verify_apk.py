from pathlib import Path
import zipfile,struct as s,hashlib as h,zlib
from cryptography import x509
from cryptography.hazmat.primitives import hashes,serialization
from cryptography.hazmat.primitives.asymmetric import padding
import sys
p=Path(sys.argv[1] if len(sys.argv)>1 else 'outputs/trailtab/TrailTab.apk');a=p.read_bytes();u=lambda a,o=0:s.unpack_from('<I',a,o)[0]
def lp(b,o=0):n=u(b,o);return b[o+4:o+4+n],o+4+n
e=a.rfind(b'PK\x05\x06');cd=u(a,e+16);assert a[cd-16:cd]==b'APK Sig Block 42'
size=s.unpack_from('<Q',a,cd-24)[0];start=cd-size-8;assert s.unpack_from('<Q',a,start)[0]==size
pairlen=s.unpack_from('<Q',a,start+8)[0];assert u(a,start+16)==0x7109871a
val=a[start+20:start+16+pairlen];seq,_=lp(val);signer,_=lp(seq);sd,k=lp(signer);sigs,k=lp(signer,k);pub,k=lp(signer,k)
rec,_=lp(sigs);assert u(rec)==0x103;sig,_=lp(rec,4)
certs,k=lp(sd,lp(sd)[1]);cert,_=lp(certs);c=x509.load_der_x509_certificate(cert)
assert c.public_key().public_bytes(serialization.Encoding.DER,serialization.PublicFormat.SubjectPublicKeyInfo)==pub
c.public_key().verify(sig,sd,padding.PKCS1v15(),hashes.SHA256())
digs,_=lp(sd);rec,_=lp(digs);assert u(rec)==0x103;expected,_=lp(rec,4)
end=bytearray(a[e:]);s.pack_into('<I',end,16,start);ds=[]
for sec in [a[:start],a[cd:e],end]:
 for i in range(0,len(sec),1048576):
  part=sec[i:i+1048576];ds.append(h.sha256(b'\xa5'+s.pack('<I',len(part))+part).digest())
assert expected==h.sha256(b'\x5a'+s.pack('<I',len(ds))+b''.join(ds)).digest()
with zipfile.ZipFile(p) as z:
 assert z.testzip() is None
 dex=z.read('classes.dex');assert dex[12:32]==h.sha1(dex[32:]).digest() and u(dex,8)==zlib.adler32(dex[12:])&0xffffffff
 assert u(dex,32)==len(dex)
 ax=z.read('AndroidManifest.xml');assert u(ax,4)==len(ax)
print('PASS: APK v2 RSA signature, certificate public key, content digest, ZIP integrity, DEX checksum and manifest length')
