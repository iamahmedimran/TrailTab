"""Independent sanity checks for the custom Android binary/protobuf manifests and payloads.
Not a substitute for official bundletool/apksigner or real-device tests.
Usage: python tests/verify_release.py APK AAB
"""
from pathlib import Path
import hashlib, struct, sys, zipfile, zlib
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from release_config import APP_ID, VERSION_NAME, VERSION_CODE, MIN_SDK, TARGET_SDK
U32=lambda b,o=0: struct.unpack_from('<I',b,o)[0]
U16=lambda b,o=0: struct.unpack_from('<H',b,o)[0]
NULL=0xffffffff

def apk_manifest(data):
    assert U16(data)==3 and U32(data,4)==len(data)
    nodes=[]; strings=[]; offset=8
    while offset<len(data):
        t,header,n=struct.unpack_from('<HHI',data,offset)
        assert n>=header>=8 and offset+n<=len(data)
        c=data[offset:offset+n]
        if t==1:
            count=U32(c,8); start=U32(c,20); assert U32(c,16)&0x100
            for i in range(count):
                x=start+U32(c,header+4*i); length=c[x+1]; assert c[x]<128 and length<128
                strings.append(c[x+2:x+2+length].decode('utf-8'))
        elif t==0x102:
            tag=strings[U32(c,20)]; attrstart,attrsize,count=struct.unpack_from('<HHH',c,24)
            a={}
            for i in range(count):
                p=16+attrstart+i*attrsize; _,name,raw=struct.unpack_from('<III',c,p)
                typ=c[p+15]; val=U32(c,p+16)
                a[strings[name]]=strings[val] if typ==3 else bool(val) if typ==18 else val
            nodes.append((tag,a))
        offset+=n
    assert offset==len(data)
    return nodes

def pb(data):
    pos=0
    def varint():
        nonlocal pos
        n=0;s=0
        while True:
            a=data[pos];pos+=1;n|=(a&127)<<s
            if a<128:return n
            s+=7
            assert s<=63
    fields={}
    while pos<len(data):
        key=varint(); f,typ=key>>3,key&7
        if typ==0: value=varint()
        elif typ==2:
            size=varint();assert pos+size<=len(data);value=data[pos:pos+size];pos+=size
        else: raise AssertionError(f'Unexpected protobuf wire type {typ}')
        fields.setdefault(f,[]).append(value)
    return fields

def bundle_manifest(data):
    nodes=[]
    def visit(node):
        element=pb(pb(node)[1][0])
        tag=element[3][0].decode(); a={}
        for field in element.get(4,[]):
            att=pb(field); name=att[2][0].decode(); raw=att[3][0].decode()
            if name in ('versionCode','minSdkVersion','targetSdkVersion'): value=int(raw)
            elif name in ('configChanges','windowSoftInputMode'): value=int(raw,0)
            elif name in ('exported','grantUriPermissions','allowBackup','usesCleartextTraffic','enableOnBackInvokedCallback'):value=raw=='true'
            else:value=raw
            a[name]=value
        nodes.append((tag,a))
        for child in element.get(5,[]):visit(child)
    visit(data)
    return nodes

def check_manifest(nodes):
    def one(tag):
        value=[a for t,a in nodes if t==tag];assert len(value)==1,(tag,value);return value[0]
    m=one('manifest');sdk=one('uses-sdk');app=one('application');activity=one('activity');provider=one('provider')
    assert (m['package'],m['versionName'],m['versionCode'])==(APP_ID,VERSION_NAME,VERSION_CODE),m
    assert (sdk['minSdkVersion'],sdk['targetSdkVersion'])==(MIN_SDK,TARGET_SDK),sdk
    assert app['allowBackup'] is False and app['usesCleartextTraffic'] is False
    assert activity['name']==APP_ID+'.MainActivity' and activity['exported'] is True
    assert activity['windowSoftInputMode']==0x10
    assert provider['name']==APP_ID+'.PhotoProvider' and provider['authorities']==APP_ID+'.photos'
    assert provider['exported'] is False and provider['grantUriPermissions'] is True
    assert not [t for t,a in nodes if t.startswith('uses-permission')],nodes
    assert one('action')['name']=='android.intent.action.MAIN'
    assert one('category')['name']=='android.intent.category.LAUNCHER'
    print(f'  {m["package"]} {m["versionName"]} (code {m["versionCode"]}), SDK {sdk["minSdkVersion"]}/{sdk["targetSdkVersion"]}; private photo provider; no permissions')

def check_dex(dex):
    assert dex[:4]==b'dex\n' and dex[12:32]==hashlib.sha1(dex[32:]).digest()
    assert U32(dex,8)==zlib.adler32(dex[12:])&0xffffffff and U32(dex,32)==len(dex)
    for cls in (b'Lcom/trailtab/app/MainActivity;',b'Lcom/trailtab/app/PhotoProvider;',b'Lcom/trailtab/app/PhotoChooser;',b'Lcom/trailtab/app/PageClient;',b'Lcom/trailtab/app/CrashLog;'):assert cls in dex,cls

def check(path,bundle):
    with zipfile.ZipFile(path) as z:
        assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()))
        if bundle:
            for entry in ('BundleConfig.pb','base/resources.pb'):assert z.read(entry)
            check_manifest(bundle_manifest(z.read('base/manifest/AndroidManifest.xml')))
            dex=z.read('base/dex/classes.dex');html=z.read('base/assets/index.html');logo=z.read('base/res/drawable/trailtab_logo.png')
        else:
            assert z.read('resources.arsc')
            check_manifest(apk_manifest(z.read('AndroidManifest.xml')))
            dex=z.read('classes.dex');html=z.read('assets/index.html');logo=z.read('res/drawable/trailtab_logo.png')
        check_dex(dex)
        assert dex==(ROOT/'android/classes.dex').read_bytes()
        assert html==(ROOT/'assets/index.html').read_bytes()==(ROOT/'docs/index.html').read_bytes()
        assert logo==(ROOT/'assets/logo.png').read_bytes()
        assert f'TrailTab · Version {VERSION_NAME}'.encode() in html
    assert b'TrailTab 1.12 on ' in dex
    print(f'PASS: {Path(path).name} manifest, payload, DEX and ZIP integrity')
if __name__=='__main__':
    if len(sys.argv)!=3:raise SystemExit(__doc__)
    check(sys.argv[1],False);check(sys.argv[2],True)
