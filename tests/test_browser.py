from playwright.sync_api import sync_playwright
from pathlib import Path
import os, tempfile
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH') or None, args=['--no-sandbox'])
 out=Path(tempfile.mkdtemp(prefix='trailtab-browser-'))
 c=b.new_context(viewport={'width':393,'height':852},device_scale_factor=1,is_mobile=True,has_touch=True)
 pg=c.new_page()
 errors=[];pg.on('pageerror',lambda e:errors.append(str(e)))
 pg.goto((Path(__file__).resolve().parents[1]/'assets/index.html').as_uri())
 pg.get_by_text('Explore with a sample trip').click()
 pg.get_by_text('Trip spending').wait_for()
 assert pg.evaluate("sum(tget().expenses.map(e=>e.amount))")==2085000
 assert pg.evaluate("sum(Object.values(totals(tget())))")==0
 pg.screenshot(path=str(out/'trip.png'))
 pg.get_by_text('Add expense',exact=False).first.click()
 pg.locator('#et').fill('Test coffee');pg.locator('#ea').fill('100.01')
 pg.get_by_text('Save expense',exact=True).click()
 assert pg.evaluate("sum(Object.values(tget().expenses.at(-1).shares))")==10001
 pg.get_by_text('Balances',exact=True).click()
 pg.get_by_text('Record settlement',exact=True).first.click()
 pg.get_by_text('Record payment',exact=True).last.click()
 assert pg.evaluate("tget().settlements.length")==1
 assert pg.evaluate("sum(Object.values(totals(tget())))")==0
 pg.screenshot(path=str(out/'balances.png'))
 pg.get_by_text('Insights',exact=True).click()
 pg.screenshot(path=str(out/'insights.png'))
 pg.reload()
 assert pg.evaluate('state.trips.length')==1
 assert pg.evaluate('state.trips[0].expenses.length')==5
 assert pg.evaluate('validate(state)')==True
 assert not errors,errors
 print('PASS: sample, exact rounding, balances, settlement, persistent storage, validation, no page errors')
 b.close()
