from playwright.sync_api import sync_playwright
from pathlib import Path
import os
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH') or None,args=['--no-sandbox'])
 pg=b.new_page(viewport={'width':360,'height':780})
 pg.route('https://trailtab.test/',lambda r:r.fulfill(body=(Path(__file__).resolve().parents[1]/'assets/index.html').read_text(encoding='utf-8'),content_type='text/html'))
 errors=[];pg.on('pageerror',lambda e:errors.append(str(e)))
 pg.goto('https://trailtab.test/')
 pg.evaluate('tripForm()');assert not pg.locator('#currencySearch').is_visible()
 pg.locator('#currencyToggle').click();assert pg.locator('.currency-option').count()==120
 pg.locator('#currencySearch').fill('Thai');assert pg.locator('.currency-option').count()==1
 pg.locator('.currency-option').click();assert pg.locator('#tc').input_value()=='THB';assert not pg.locator('#currencySearch').is_visible()
 pg.locator('#currencyToggle').click();assert pg.locator('.currency-option').count()==120
 pg.evaluate('androidBack()');assert not pg.locator('#currencyPanel').is_visible()
 pg.evaluate('androidBack()');assert not pg.locator('#overlay').is_visible()
 pg.evaluate('androidBack()');assert pg.get_by_text('Exit TrailTab?').is_visible();pg.get_by_text('Cancel',exact=True).click()
 pg.evaluate("go('settings')");pg.locator('#themeChoice').select_option('dark');assert pg.locator('html').get_attribute('data-theme')=='dark'
 pg.reload();assert pg.locator('html').get_attribute('data-theme')=='dark'
 pg.evaluate("go('settings')");pg.locator('#themeChoice').select_option('light');assert pg.locator('html').get_attribute('data-theme')=='light'
 # Bottom bar: Trips, Activity, + and Settings stay inside the bar, evenly spaced, with a larger +.
 for width in (320,390,740):
  pg.set_viewport_size({'width':width,'height':780});boxes=[e.bounding_box() for e in pg.locator('#nav button').all()];bar=pg.locator('#nav').bounding_box()
  mid=[q['x']+q['width']/2 for q in boxes];gaps=[mid[i+1]-mid[i] for i in range(3)];assert max(gaps)-min(gaps)<2,gaps
  assert boxes[2]['height']>boxes[0]['height'];assert all(boxes[i]['y']>=bar['y'] and boxes[i]['y']+boxes[i]['height']<=bar['y']+bar['height'] for i in (0,1,3))
 pg.set_viewport_size({'width':360,'height':780})
 # Every large card does something when tapped; dragging the 3D scene does not trigger it.
 pg.evaluate("state={trips:[]};go('trips')");assert pg.get_by_text('Expenses logged').count()==0;assert pg.get_by_text('Open settlements').count()==0
 pg.locator('.hero').click(position={'x':40,'y':40});assert pg.get_by_text('New adventure').is_visible();pg.evaluate('closeSheet()')
 pg.evaluate('demo()');pg.evaluate("go('trips')");pg.wait_for_timeout(900);b2=pg.locator('#scene').bounding_box();x0,y0=b2['x']+100,b2['y']+100
 pg.mouse.move(x0,y0);pg.mouse.down();pg.mouse.move(x0+60,y0,steps=5);pg.mouse.up();assert pg.evaluate('page')=='trips'
 pg.mouse.click(x0,y0);assert pg.evaluate('page')=='trip'
 pg.get_by_text('to settle').click();assert pg.evaluate('tab')=='balances';pg.evaluate("setTab('expenses')");pg.get_by_text('You are owed').click();assert pg.evaluate('tab')=='balances'
 pg.locator('.hero').focus();pg.keyboard.press('Enter');assert pg.evaluate('tab')=='insights'
 pg.evaluate("demo();go('trips')");pg.locator('.hero').click(position={'x':40,'y':40});assert pg.evaluate('page')=='trips'
 pg.evaluate("state={trips:[]}")
 # Date fields show a country-neutral date, follow edits, and keep the stored value ISO.
 pg.evaluate('demo()');pg.evaluate('expenseForm()');pg.locator('#ePayd').fill('2026-12-30');pg.locator('#ePayt').fill('18:28:58');assert pg.locator('#sheet .pick span').all_inner_texts()==['Dec 30, 2026','6:28 PM']
 pg.locator('#et').fill('Dinner');pg.locator('#ea').fill('1000');pg.locator('#eMethod').select_option('Cash');pg.get_by_text('Save expense',exact=True).click()
 assert pg.evaluate("tget().expenses.at(-1).date+' '+tget().expenses.at(-1).time")=='2026-12-30 18:28:58';assert '6:28\u00a0PM (Cash)' in pg.locator('main').inner_text();assert '5 records' in pg.locator('main').inner_text()
 assert not errors,errors
 print('PASS: currency dropdown, 120 options, search, selection, back navigation, exit cancel, working cards, theme persistence, readable dates')
 b.close()
