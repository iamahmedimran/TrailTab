"""Real-browser checks: settle while saving an expense, and settle several balances at once."""
from playwright.sync_api import sync_playwright
from pathlib import Path
import os
HTML=(Path(__file__).resolve().parents[1]/'assets/index.html').read_text(encoding='utf-8');URL='https://trailtab.test/'
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH') or None,args=['--no-sandbox'])
 pg=b.new_page(viewport={'width':390,'height':844});errors=[];pg.on('pageerror',lambda e:errors.append(str(e)));messages=[]
 pg.on('dialog',lambda d:(messages.append(d.message),d.accept()));pg.route(URL,lambda r:r.fulfill(body=HTML,content_type='text/html'));pg.goto(URL);E=pg.evaluate
 E("()=>{let ids=['me1','nila1','arif1','sam1'];state={trips:[{id:'trip1',name:'T',destination:'',date:'2026-12-30',currency:'BDT',budget:0,people:['Me','Nila','Arif','Sam'].map((name,i)=>({id:ids[i],name})),expenses:[],settlements:[]}]};save();openTrip('trip1')}")
 bal=lambda:E("totals(tget())");chip=lambda n:pg.locator('.chip',has_text=n);save=lambda:pg.get_by_text('Save expense',exact=True).click()
 def new(title,amount):
  E('expenseForm()');pg.locator('#et').fill(title);pg.locator('#ea').fill(str(amount))
 # Everyone: the whole expense is squared at once, including rounding units.
 new('Dinner','100.01');chip('Everyone').click();assert pg.locator('.chip.on').count()==4;save()
 assert set(bal().values())=={0};assert E('tget().settlements.length')==3;assert E('debts(tget()).length')==0;assert E('validate(state)')
 # Two of three people: only the last one still owes.
 new('Taxi','400');chip('Nila').click();chip('Arif').click();save();assert bal()=={'me1':10000,'nila1':0,'arif1':0,'sam1':-10000}
 # Editing the expense updates its settlements, and changing the payer moves them.
 eid=E('tget().expenses[1].id');E("id=>expenseForm(id)",eid);assert pg.locator('.chip.on').count()==2;pg.locator('#ea').fill('800');save();assert bal()=={'me1':20000,'nila1':0,'arif1':0,'sam1':-20000}
 E("id=>expenseForm(id)",eid);pg.locator('#ep').select_option('nila1');assert chip('Nila').count()==0;save();assert bal()=={'me1':-20000,'nila1':40000,'arif1':0,'sam1':-20000}
 # A person taken out of the split is not settled; one person alone gets no "Everyone" button.
 E('expenseForm()');pg.locator('#persons input[data-id=arif1]').uncheck();pg.locator('#persons input[data-id=sam1]').uncheck();assert chip('Everyone').count()==0;assert chip('Nila').count()==1;E('closeSheet()')
 # History names the expense; deleting the expense removes its settlements too.
 E("setTab('balances')");assert 'For Taxi' in pg.locator('main').inner_text();E("id=>deleteExpense(id)",eid);assert '1 settlement ' in messages[-1];assert set(bal().values())=={0}
 # Balances: settle some, then everyone.
 new('Hotel','400');save();E("setTab('balances')");pg.get_by_text('Settle everyone together').click();assert pg.locator('#settleGo').inner_text()=='Settle 3 payments'
 pg.locator('.settleRow input').nth(0).uncheck();pg.locator('#settleGo').click();assert 'Tick at least one' in pg.locator('#error').inner_text()
 pg.locator('.settleRow input').nth(1).check();assert pg.locator('#settleGo').inner_text()=='Settle 1 payment';pg.locator('#gMethod').select_option('Cash');pg.locator('#settleGo').click();assert E('debts(tget()).length')==2
 pg.get_by_text('Settle everyone together').click();pg.locator('#settleGo').click();assert set(bal().values())=={0};assert pg.get_by_text('Settle everyone together').count()==0;assert E('validate(state)')
 assert not E("validate({trips:state.trips.map(t=>({...t,settlements:t.settlements.map(s=>({...s,expenseId:'\"><img>'}))}))})")
 assert not errors,errors
 print('PASS: settle with an expense (one, several, everyone), edits, payer change, deletion, settle balances together')
 b.close()
