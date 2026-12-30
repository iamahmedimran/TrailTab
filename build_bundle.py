"""Build a base-module AAB from TrailTab's native DEX and protobuf resource schema."""
import pathlib, zipfile, subprocess, tempfile, secrets, os, sys, argparse
import build
P=pathlib.Path(__file__).resolve().parent
from release_config import APP_ID as APP, VERSION_NAME as VERSION, VERSION_CODE as CODE, MIN_SDK, TARGET_SDK
URI='http://schemas.android.com/apk/res/android'

def varint(n):
    b=bytearray()
    while n>=128:
        b.append((n&127)|128); n >>= 7
    b.append(n); return bytes(b)
def v(field,n): return varint(field<<3)+varint(n)
def m(field,data):
    if isinstance(data,str): data=data.encode()
    return varint((field<<3)|2)+varint(len(data))+data
# aapt.pb.XmlAttribute: namespace, name, value, resource id, compiled Item.
ids={'label':0x01010001,'icon':0x01010002,'name':0x01010003,'exported':0x01010010,'authorities':0x01010018,'grantUriPermissions':0x0101001b,'configChanges':0x0101001f,'minSdkVersion':0x0101020c,'targetSdkVersion':0x01010270,'versionCode':0x0101021b,'windowSoftInputMode':0x0101022b,'versionName':0x0101021c,'allowBackup':0x01010280,'usesCleartextTraffic':0x010104ec,'enableOnBackInvokedCallback':0x0101066c}
def attr(name,val,kind='str',android=True):
    if not android: return m(2,name)+m(3,str(val))
    if kind=='str': raw=val; item=m(2,m(1,val))
    elif kind=='int': raw=str(val); item=m(7,v(6,val))
    elif kind=='hex': raw='0x%x'%val; item=m(7,v(7,val))
    elif kind=='bool': raw='true' if val else 'false'; item=m(7,v(8,int(val)))
    elif kind=='ref': raw='@drawable/trailtab_logo'; item=m(1,v(2,val)+m(3,APP+':drawable/trailtab_logo'))
    return m(1,URI)+m(2,name)+m(3,raw)+v(5,ids[name])+m(6,item)
def el(name,attrs=(),children=(),root=False):
    elem=(m(1,m(1,'android')+m(2,URI)) if root else b'')+m(3,name)
    elem+=b''.join(m(4,a) for a in attrs)+b''.join(m(5,c) for c in children)
    return m(1,elem)
def manifest():
    intent=el('intent-filter',children=[el('action',[attr('name','android.intent.action.MAIN')]),el('category',[attr('name','android.intent.category.LAUNCHER')])])
    activity=el('activity',[attr('name',APP+'.MainActivity'),attr('exported',True,'bool'),attr('configChanges',0x1ff0,'hex'),attr('windowSoftInputMode',0x10,'hex')],[intent])
    provider=el('provider',[attr('name',APP+'.PhotoProvider'),attr('exported',False,'bool'),attr('authorities',APP+'.photos'),attr('grantUriPermissions',True,'bool')])
    app=el('application',[attr('label','TrailTab'),attr('icon',0x7f010000,'ref'),attr('allowBackup',False,'bool'),attr('usesCleartextTraffic',False,'bool'),attr('enableOnBackInvokedCallback',False,'bool')],[activity,provider])
    sdk=el('uses-sdk',[attr('minSdkVersion',MIN_SDK,'int'),attr('targetSdkVersion',TARGET_SDK,'int')])
    return el('manifest',[attr('package',APP,android=False),attr('versionCode',CODE,'int'),attr('versionName',VERSION)],[sdk,app],root=True)
def table():
    # ResourceTable -> Package -> Type -> Entry -> ConfigValue -> Value -> Item/FileReference.
    file=m(1,'res/drawable/trailtab_logo.png')+v(2,1)
    cv=m(1,b'')+m(2,m(4,m(5,file)))
    entry=m(1,v(1,0))+m(2,'trailtab_logo')+m(6,cv)
    typ=m(1,v(1,1))+m(2,'drawable')+m(3,entry)
    pkg=m(1,v(1,0x7f))+m(2,APP)+m(3,typ)
    return m(2,pkg)
def main():
    parser=argparse.ArgumentParser(description='Build TrailTab AAB; use --unsigned for the Play upload key workflow.')
    parser.add_argument('output',nargs='?',default=str(P/'dist/TrailTab.aab'))
    parser.add_argument('--unsigned',action='store_true',help='Build without a signing key (sign with the registered Play upload key afterward)')
    args=parser.parse_args()
    OUT=pathlib.Path(args.output).resolve()
    if not args.unsigned:
        key,cert=build.get_signing_material()
    OUT.parent.mkdir(parents=True,exist_ok=True)
    # Bundletool-compatible config (no split overrides); no native ABI libraries.
    config=m(1,m(2,'1.18.2'))
    with tempfile.TemporaryDirectory() as td:
        td=pathlib.Path(td)
        with zipfile.ZipFile(OUT,'w',zipfile.ZIP_DEFLATED) as z:
            z.writestr('BundleConfig.pb',config)
            z.writestr('base/manifest/AndroidManifest.xml',manifest())
            z.writestr('base/resources.pb',table())
            z.writestr('base/dex/classes.dex',build.make_dex())
            z.write(P/'assets/index.html','base/assets/index.html')
            z.write(P/'assets/logo.png','base/res/drawable/trailtab_logo.png')
        if not args.unsigned:
            # Sign only with the explicitly configured key. Use a temporary protected key container.
            env=dict(os.environ,TRAILTAB_KEYPASS=secrets.token_urlsafe(32))
            ks=td/'signing.p12'
            subprocess.run(['openssl','pkcs12','-export','-inkey',str(key),'-in',str(cert),'-name','trailtab','-out',str(ks),'-passout','env:TRAILTAB_KEYPASS'],check=True,env=env)
            js=['java','-m','jdk.jartool/sun.security.tools.jarsigner.Main']
            subprocess.run(js+['-keystore',str(ks),'-storetype','PKCS12','-storepass:env','TRAILTAB_KEYPASS','-sigalg','SHA256withRSA','-digestalg','SHA-256',str(OUT),'trailtab'],check=True,env=env)
            subprocess.run(js+['-verify','-verbose','-certs',str(OUT)],check=True)
    with zipfile.ZipFile(OUT) as z:
        assert z.testzip() is None
        assert z.read('base/manifest/AndroidManifest.xml')==manifest()
        assert z.read('base/resources.pb')==table()
        assert z.read('base/dex/classes.dex')==build.make_dex()
    print('Built unsigned AAB (sign with your registered Play upload key):' if args.unsigned else 'Built and JAR-signature verified:',OUT)
if __name__=='__main__':main()
