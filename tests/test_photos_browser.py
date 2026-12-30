"""Real-browser checks: cash memo photos (add, view, save, remove, backup, restore, PDF) and 3D motion."""
from playwright.sync_api import sync_playwright
from pathlib import Path
import base64, json, os, re, tempfile
ROOT=Path(__file__).resolve().parents[1]
HTML=(ROOT/'assets/index.html').read_text(encoding='utf-8');URL='https://trailtab.test/'
MEMO=str(ROOT/'tests/fixtures/page.jpg');TMP=Path(tempfile.mkdtemp())
KEYS="photoTx('readonly',s=>s.getAllKeys())"
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH') or None,args=['--no-sandbox']);errors=[]
 def page(init=None):
  pg=b.new_context(viewport={'width':390,'height':844},accept_downloads=True).new_page()
  pg.on('pageerror',lambda e:errors.append(str(e)));pg.on('console',lambda m:errors.append(m.text) if m.type=='error' else None);pg.on('dialog',lambda d:d.accept())
  if init:pg.add_init_script(init)
  pg.route(URL,lambda r:r.fulfill(body=HTML,content_type='text/html'));pg.goto(URL);return pg
 def until(pg,expr):
  for _ in range(60):
   if pg.evaluate(expr):return
   pg.wait_for_timeout(100)
  raise AssertionError(expr)
 def pdf(pg,name):
  with pg.expect_download() as d:pg.get_by_text('Download PDF').click()
  d.value.save_as(TMP/name);return len(re.findall(rb'/Type /Page ',(TMP/name).read_bytes()))
 pg=page();pg.evaluate('demo()');plain=pdf(pg,'plain.pdf')
 # Add two photos to an expense; they are stored, listed and survive a reload.
 pg.evaluate('expenseForm(tget().expenses[0].id)');pg.locator('#photoInput').set_input_files([MEMO,MEMO]);until(pg,'draftPhotos.length===2&&!photoBusy')
 pg.get_by_text('Save expense',exact=True).click();assert pg.get_by_text('2 photos').is_visible();assert pg.evaluate('validate(state)')
 pg.reload();pg.evaluate('openTrip(state.trips[0].id)');pg.evaluate('expenseForm(tget().expenses[0].id)');until(pg,"[...document.querySelectorAll('#photoStrip img')].every(i=>i.naturalWidth>0)")
 pg.get_by_label('View photo 1').click();pg.locator('#viewer img').wait_for();pg.evaluate('androidBack()');assert not pg.locator('#viewer').is_visible();assert pg.locator('#overlay').is_visible()
 # An abandoned photo is discarded; saved ones stay.
 pg.locator('#photoInput').set_input_files(MEMO);until(pg,'draftPhotos.length===3&&!photoBusy');pg.evaluate('closeSheet()');pg.wait_for_timeout(200);assert len(pg.evaluate(KEYS))==2
 # The limit holds and an unreadable file is refused.
 pg.evaluate('expenseForm()');pg.locator('#photoInput').set_input_files([MEMO]*6);until(pg,'draftPhotos.length===4&&!photoBusy');assert pg.locator('.photoAdd').count()==0;pg.evaluate('closeSheet()')
 # Gallery and camera are separate inputs; the camera button appears only where there is a camera to open.
 pg.evaluate('expenseForm()');assert pg.get_by_role('button',name='Gallery').is_visible();assert pg.get_by_role('button',name='Take photo').count()==0
 pg.evaluate('window.TrailTabNative={};drawPhotos()');assert pg.get_by_role('button',name='Take photo').is_visible();assert pg.locator('#photoCamera').get_attribute('capture')=='environment'
 pg.locator('#photoCamera').set_input_files(MEMO);until(pg,'draftPhotos.length===1&&!photoBusy');pg.evaluate('delete window.TrailTabNative;closeSheet()');pg.wait_for_timeout(200)
 bad=TMP/'bad.jpg';bad.write_bytes(b'not a picture');pg.evaluate('expenseForm()');pg.locator('#photoInput').set_input_files(str(bad));until(pg,"!photoBusy&&$('toast').textContent.includes('could not be opened')");assert pg.evaluate('draftPhotos.length')==0;pg.evaluate('closeSheet()')
 assert pdf(pg,'photos.pdf')>plain
 # Backup file carries photos and restores them on a clean device.
 pg.evaluate('backup()')
 with pg.expect_download() as d:pg.get_by_text('Save backup file').click()
 d.value.save_as(TMP/'backup.json');data=json.loads((TMP/'backup.json').read_text(encoding='utf-8'));assert len(data['photos'])==2
 new=page();new.evaluate('restoreForm()');new.locator('#importFile').set_input_files(str(TMP/'backup.json'));until(new,'state.trips.length===1');assert len(new.evaluate(KEYS))==2
 # Unsafe photo data in a backup is refused.
 for key,value in [('x"y','data:image/jpeg;base64,AAAA'),('ab1','data:text/html;base64,AAAA'),('ab1','"><img src=x>')]:
  assert not new.evaluate('d=>validate(d)',{**data,'photos':{key:value}})
 # Removing one photo, then deleting the expense, frees the storage.
 pg.evaluate('closeSheet()');pg.evaluate('expenseForm(tget().expenses[0].id)');pg.get_by_label('Remove photo 1').click();pg.get_by_text('Save expense',exact=True).click();pg.wait_for_timeout(200);assert len(pg.evaluate(KEYS))==1
 pg.evaluate('deleteExpense(tget().expenses[0].id)');pg.wait_for_timeout(200);assert pg.evaluate(KEYS)==[]
 # Motion is always on, even if an older version had saved it as off; Settings is reached from the bottom bar only.
 pg.evaluate("localStorage.setItem('trailtab.motion','off')");pg.reload();pg.wait_for_timeout(300)
 until(pg,"$('scene').width!==300&&$('scene').style.opacity===''")
 shot="$('scene').toDataURL()";a=pg.evaluate(shot);pg.wait_for_timeout(300);assert pg.evaluate(shot)!=a;assert len(a)>5000
 assert pg.get_by_role('button',name='Settings').count()==1;pg.get_by_role('button',name='Settings').click();assert pg.locator('#motionChoice').count()==0;assert pg.locator('#themeChoice').is_visible()
 assert pg.evaluate("document.fonts.load('700 20px \"Poppins\"','Trip').then(f=>f.length)")==1;assert pg.evaluate("document.fonts.load('700 20px \"Hind Siliguri\"','ভ্রমণ').then(f=>f.length)")==1
 # Without photo storage the expense form still works.
 pg=page("Object.defineProperty(window,'indexedDB',{get(){throw new DOMException('denied','SecurityError')}})");pg.evaluate('demo()');pg.evaluate('expenseForm()');pg.locator('#photoInput').set_input_files(MEMO);until(pg,"!photoBusy&&$('toast').textContent.includes('Photo not saved')")
 pg.locator('#et').fill('No photo');pg.locator('#ea').fill('10');pg.get_by_text('Save expense',exact=True).click();assert pg.evaluate("tget().expenses.at(-1).title")=='No photo'
 assert not errors,errors
 print('PASS: photo add/view/limit/discard/remove, backup and restore with photos, PDF evidence pages, always-on motion, embedded font')
 b.close()
