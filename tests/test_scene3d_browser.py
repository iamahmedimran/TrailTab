"""Real-browser checks for the rendered 3D scenes: no WebGL is used, every frame opens, scenes move and can be dragged, and the plain drawings take over when pictures cannot be shown."""
from playwright.sync_api import sync_playwright
from pathlib import Path
import os
PAGE=Path(__file__).resolve().parents[1]/'assets/index.html';URL=PAGE.as_uri();CODE=PAGE.read_text().split('<!--frames-->')[0];assert not any(w in CODE for w in ("'webgl",'"webgl','createShader','WebGL2RenderingContext'))
SPY="window.kinds=new Set();{let g=HTMLCanvasElement.prototype.getContext;HTMLCanvasElement.prototype.getContext=function(k,...a){kinds.add(k);return g.call(this,k,...a)}}"
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH') or None,args=['--no-sandbox']);errors=[]
 def page(before=''):
  c=b.new_context(viewport={'width':393,'height':852},timezone_id='Asia/Dhaka');c.add_init_script(SPY+before);pg=c.new_page();pg.on('pageerror',lambda e:errors.append(str(e)));pg.goto(URL);return pg
 def until(pg,expr):
  for _ in range(100):
   if pg.evaluate(expr):return
   pg.wait_for_timeout(100)
  raise AssertionError('Timed out: '+expr)
 shot="$('scene').toDataURL()";pg=page()
 # Every frame of every scene is a real picture with a clear background.
 for kind in ['island','bag','wallet','swap','compass','add']:
  r=pg.evaluate("""async k=>{let c=clip(k),small=document.createElement('canvas').getContext('2d',{willReadFrequently:true}),seen=[],sizes=new Set();for(let p of c.parts){let i=await createImageBitmap(p);sizes.add(i.width);small.clearRect(0,0,32,32);small.drawImage(i,0,0,32,32);i.close();let d=small.getImageData(0,0,32,32).data,n=0;for(let j=3;j<d.length;j+=4)if(d[j]>200)n++;seen.push(n)}return {frames:c.parts.length,min:Math.min(...seen),corner:small.getImageData(0,0,1,1).data[3],sizes:[...sizes]}}""",kind)
  assert r['frames']>=48 and r['min']>60 and r['corner']<60 and len(r['sizes'])==1,(kind,r)
 # The scenes move, can be dragged, keep few frames in memory and stay decorative for screen readers.
 pg=page();until(pg,"$('scene').style.opacity===''&&document.querySelector('.nav .on3')");a=pg.evaluate(shot);pg.wait_for_timeout(400);assert pg.evaluate(shot)!=a
 pg.evaluate("demo()");until(pg,"document.querySelectorAll('.m3.on').length>=7&&$('scene').style.opacity===''");assert pg.locator('.m3:not([aria-hidden=true])').count()==0
 assert pg.evaluate("getComputedStyle(document.querySelector('.orb>.i')).visibility")=='hidden';assert pg.evaluate("getComputedStyle(document.querySelector('.avatar')).backgroundImage").startswith('url("data:image/webp')
 t=pg.evaluate('scene.turn');q=pg.locator('#scene').bounding_box();pg.mouse.move(q['x']+100,q['y']+100);pg.mouse.down();pg.mouse.move(q['x']+200,q['y']+100,steps=6);assert pg.evaluate('scene.turn')-t>1;pg.mouse.up()
 pg.wait_for_timeout(3000);assert pg.evaluate('Object.values(clips).every(c=>!c||c.got.size<=14)');assert pg.evaluate('[...kinds].join()')=='2d'
 # Pictures unavailable or damaged: the plain drawings and icons are used, without an error.
 for before in ["delete window.createImageBitmap;window.createImageBitmap=undefined;","window.createImageBitmap=()=>Promise.reject(Error('damaged'));"]:
  pg=page(before);pg.evaluate('demo()');until(pg,"$('scene').style.opacity===''");a=pg.evaluate(shot);pg.wait_for_timeout(400);assert pg.evaluate(shot)!=a and len(a)>5000;assert pg.evaluate("getComputedStyle(document.querySelector('.orb>.i')).visibility")=='visible'
 # Still mode (little memory, or after a crash): the same pictures, drawn once and left alone.
 c=b.new_context(viewport={'width':393,'height':852});pg=c.new_page();pg.on('pageerror',lambda e:errors.append(str(e)));pg.goto(URL+'#still');pg.evaluate('demo()');until(pg,"scene.painted&&document.querySelectorAll('.m3.on').length>=7");a=pg.evaluate(shot);pg.wait_for_timeout(500);assert pg.evaluate(shot)==a;assert pg.evaluate('miniOn')==False
 # A WebView too old to read the script shows what to do instead of an empty page.
 old=PAGE.read_text().replace("<script>\n'use strict';","<script>\n'use strict';let too new;",1);assert 'let too new' in old
 c=b.new_context(viewport={'width':360,'height':640});pg=c.new_page();pg.route('http://trailtab.test/',lambda r:r.fulfill(body=old,content_type='text/html'));pg.goto('http://trailtab.test/');assert pg.get_by_text('Please update WebView').is_visible()
 # Nothing runs off the side on small phones, large phones or tablets.
 for w,h in [(280,653),(320,568),(360,640),(412,915),(768,1024),(915,412)]:
  c=b.new_context(viewport={'width':w,'height':h},is_mobile=True,has_touch=True);pg=c.new_page();pg.on('pageerror',lambda e:errors.append(str(e)));pg.goto(URL)
  for step in ["1","demo()","setTab('balances')","setTab('insights')","go('activity')","go('settings')","go('trips')"]:
   pg.evaluate(step);assert pg.evaluate('document.documentElement.scrollWidth-innerWidth')<=0,(w,step)
  for form in ['tripForm()','openTrip(state.trips[0].id);expenseForm()','memberForm()','settleForm()']:
   pg.evaluate(form);assert pg.evaluate("$('sheet').scrollWidth-$('sheet').clientWidth")<=1,(w,form)
   pg.evaluate('closeSheet()')
  c.close()
 assert not errors,errors
 print('PASS: no WebGL, every rendered frame, motion, dragging, memory limit, still mode, old WebView message, small and large screens, plain fallback');b.close()
