from playwright.sync_api import sync_playwright
from pathlib import Path
import os
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH') or None,args=['--no-sandbox'])
 pg=b.new_page(viewport={'width':360,'height':780})
 pg.route('https://trailtab.test/',lambda r:r.fulfill(body=(Path(__file__).resolve().parents[1]/'assets/index.html').read_text(),content_type='text/html'))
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
 assert not errors,errors
 print('PASS: currency dropdown, 120 options, search, selection, back navigation, exit cancel, theme persistence')
 b.close()
