"""Renders the detailed 3D models to picture frames and stores them in the app page.

The renderer (engine.js) needs WebGL2, which crashed the graphics driver of some phones, so it runs only here and never in the app.
Run after changing models.js or engine.js:  python tools/scene3d/bake.py     (needs Playwright; set CHROMIUM_PATH to use another Chrome)
"""
from pathlib import Path
from playwright.sync_api import sync_playwright
import base64, json, os, re
here=Path(__file__).resolve().parent;root=here.parents[1]
# name: frames, seconds in one loop, pixels, WebP quality, turn(k) as JavaScript where k runs from 0 to 1
CLIPS={'island':(240,15,448,.5,'.5+k*Math.PI*2'),'bag':(240,15,448,.5,'.5+k*Math.PI*2'),
 'wallet':(72,7,216,.6,'.38*Math.sin(k*Math.PI*2)'),'swap':(72,7,216,.6,'.38*Math.sin(k*Math.PI*2+1.4)'),'compass':(72,7,248,.6,'0'),'add':(48,6,160,.65,'0')}
ICONS=['mountain','waves','city','plane','food','transport','stay','activities','shopping','receipt']
page_text=(root/'assets/index.html').read_text()
icon_table=re.search(r'^const ICON=(\{.*\});?$',page_text,re.M).group(1)
engine=(here/'engine.js').read_text();models=(here/'models.js').read_text()
SETUP="""const sum=a=>a.reduce((x,y)=>x+y,0),readStore=()=>'full',writeStore=()=>{},toast=()=>{};const ICON=%s;
const loadImage=src=>new Promise((ok,no)=>{let i=new Image();i.onload=()=>ok(i);i.onerror=no;i.src=src});
async function iconMap(n){let c=document.createElement('canvas');c.width=c.height=128;let x=c.getContext('2d'),img=await loadImage('data:image/svg+xml;utf8,'+encodeURIComponent('<svg xmlns="http://www.w3.org/2000/svg" width="128" height="128" viewBox="-6 -6 36 36" fill="none" stroke="#fff" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round">'+ICON[n]+'</svg>'));x.fillStyle='#000';x.fillRect(0,0,128,128);x.filter='blur(1.6px)';x.drawImage(img,0,0);return c}
// Draws at twice the size and scales down, for clean edges.
function shot(kind,n,o){let big=document.createElement('canvas');big.width=big.height=n*2;if(!gl3().draw(kind,big.getContext('2d'),n*2,o))throw Error('Rendering failed');let c=document.createElement('canvas');c.width=c.height=n;let x=c.getContext('2d');x.imageSmoothingQuality='high';x.drawImage(big,0,0,n,n);return c}
const webp=(c,q)=>c.toDataURL('image/webp',q).split(',')[1];
async function clipFrame(kind,i,N,T,n,q,turnOf){let k=i/N,o={turn:turnOf(k),t:k*T},c=shot(kind,n,o),fade=k>.88?(k-.88)/.12:0;
 // Water has no natural loop: near the end, blend into the water as it is just before the start.
 if(fade){let d=shot(kind,n,{...o,t:k*T-T}),m=document.createElement('canvas');m.width=m.height=n;let x=m.getContext('2d');x.globalAlpha=1-fade;x.drawImage(c,0,0);x.globalCompositeOperation='lighter';x.globalAlpha=fade;x.drawImage(d,0,0);c=m}
 return webp(c,q)}
"""%icon_table
def looped(src,seconds):
    """Every motion is written t*speed; round each speed so that it repeats exactly once per loop."""
    base=2*3.141592653589793/seconds
    return re.sub(r'\bt\*(\d*\.?\d+)',lambda m:'t*%.9f'%(max(1,round(float(m.group(1))/base))*base),src)
def main():
    out={};still={}
    with sync_playwright() as p:
        b=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH') or None,args=['--no-sandbox','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        for name,(frames,seconds,px,quality,turn) in CLIPS.items():
            pg=b.new_page();pg.on('pageerror',lambda e:print('ERROR',str(e)[:400]));pg.set_content('<html><body></body></html>');pg.add_script_tag(content=SETUP+engine+looped(models,seconds))
            for _ in range(600):
                if pg.evaluate('!!gl3()'):break
                pg.wait_for_timeout(50)
            parts=[base64.b64decode(pg.evaluate('([k,i,N,T,n,q])=>clipFrame(k,i,N,T,n,q,k=>'+turn+')',[name,i,frames,seconds,px,quality])) for i in range(frames)]
            out[name]=','.join(str(len(x)) for x in parts)+'|'+base64.b64encode(b''.join(parts)).decode();print(name,frames,'frames',sum(map(len,parts))//1024,'KB',flush=True)
            if name=='add':
                still['ball']=pg.evaluate("webp(shot('ball',112,{}),.8)")
                for i in ICONS:still[i]=pg.evaluate("async n=>{gl3().setIcon(n,await iconMap(n));return webp(shot('badge',144,{icon:n,turn:-.2}),.8)}",i)
            pg.close()
        b.close()
    tags='<!--frames-->'+''.join('<script type="text/plain" id="clip-%s">%s</script>'%x for x in out.items())+'<script type="text/plain" id="stills">'+json.dumps(still)+'</script><!--/frames-->'
    for f in ['assets/index.html','docs/index.html']:
        s=(root/f).read_text();s=re.sub(r'<!--frames-->.*<!--/frames-->','',s,flags=re.S);assert s.count('</body></html>')==1;(root/f).write_text(s.replace('</body></html>',tags+'</body></html>'))
if __name__=='__main__':main()
