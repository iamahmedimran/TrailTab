"""Real-browser regressions: split-mode switching, failed saves, blocked/damaged storage, unsafe backups, PDF export."""
from playwright.sync_api import sync_playwright
from pathlib import Path
import os, tempfile
HTML=(Path(__file__).resolve().parents[1]/'assets/index.html').read_text(encoding='utf-8')
URL='https://trailtab.test/'
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH') or None,args=['--no-sandbox'])
 errors=[]
 def page(init=None):
  pg=b.new_context(viewport={'width':390,'height':844},accept_downloads=True).new_page()
  pg.on('pageerror',lambda e:errors.append(str(e)));pg.on('dialog',lambda d:d.accept())
  if init:pg.add_init_script(init)
  pg.route(URL,lambda r:r.fulfill(body=HTML,content_type='text/html'));pg.goto(URL);return pg
 # Amounts from an equal split must not reappear as percentages.
 pg=page();pg.evaluate('demo()');pg.evaluate('expenseForm(tget().expenses[0].id)');pg.locator('#em').select_option('percentage')
 assert pg.evaluate("[...document.querySelectorAll('.shareinput')].every(i=>i.value==='')")
 pg.evaluate("[...document.querySelectorAll('.shareinput')].forEach((i,n)=>i.value=[50,30,20][n])");pg.get_by_text('Save expense',exact=True).click()
 pg.evaluate('expenseForm(tget().expenses[0].id)');assert pg.evaluate("[...document.querySelectorAll('.shareinput')].map(i=>i.value).join()")=='50,30,20'
 assert pg.evaluate('validate(state)');pg.evaluate('closeSheet()')
 for kind in ['receipt','summary','visual']:
  pg.locator('#reportType').select_option(kind)
  with pg.expect_download() as d:pg.get_by_text('Download PDF').click()
  out=Path(tempfile.mkdtemp())/'report.pdf';d.value.save_as(out);assert out.read_bytes().startswith(b'%PDF-1.4')
 # Markup in a backup's percentages is rejected.
 assert not pg.evaluate("""()=>{let d=JSON.parse(JSON.stringify(state)),e=d.trips[0].expenses[0];e.percentages={[Object.keys(e.shares)[0]]:'"><img src=x onerror=1>'};return validate(d)}""")
 # A failed save leaves nothing behind, so retrying works once space is available.
 pg.evaluate("()=>{window.realSet=Storage.prototype.setItem;Storage.prototype.setItem=()=>{throw new DOMException('full','QuotaExceededError')}}")
 pg.evaluate('expenseForm()');pg.locator('#et').fill('Retry');pg.locator('#ea').fill('10')
 for _ in range(3):pg.get_by_text('Save expense',exact=True).click()
 pg.evaluate('()=>{Storage.prototype.setItem=window.realSet}');pg.get_by_text('Save expense',exact=True).click()
 assert pg.evaluate("tget().expenses.filter(e=>e.title==='Retry').length")==1
 # The app still opens when storage is blocked or its contents are damaged.
 pg=page("Object.defineProperty(window,'localStorage',{get(){throw new DOMException('denied','SecurityError')}})");assert pg.get_by_text('Where to next?').is_visible()
 for raw in ['{"trips":[{"id":"a"}]}','{broken']:
  pg=page();pg.evaluate("raw=>localStorage.setItem('trailtab.v1',raw)",raw);pg.reload()
  assert pg.get_by_text('Where to next?').is_visible();assert pg.evaluate("localStorage.getItem('trailtab.v1.damaged')")==raw
 assert not errors,errors
 print('PASS: split switching, PDF downloads, unsafe backup rejected, failed-save rollback, blocked and damaged storage')
 b.close()
