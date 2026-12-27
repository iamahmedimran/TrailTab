const fs=require('fs'),vm=require('vm'),assert=require('assert');
const src=fs.readFileSync(__dirname+'/../assets/index.html','utf8').split('<script>')[1].split('</script>')[0];
const els={},storage={};let checked=[];let now=Date.parse('2027-01-22T08:30:45Z');
class DeviceDate extends Date{constructor(...a){super(...(a.length?a:[now]))}static now(){return now}}
const doc={getElementById:id=>els[id]||(els[id]={style:{},classList:{add(){},remove(){}}}),querySelectorAll:s=>s.includes('checkbox')?checked.map(id=>({dataset:{id}})):[],querySelector:()=>null};
const ctx={console,Date:DeviceDate,Math,JSON,setTimeout:()=>0,clearTimeout:()=>{},window:{scrollTo:()=>{}},confirm:()=>true,document:doc,localStorage:{getItem:k=>storage[k],setItem:(k,v)=>storage[k]=v}};
vm.createContext(ctx);vm.runInContext(src,ctx);const run=s=>vm.runInContext(s,ctx),set=(id,value)=>doc.getElementById(id).value=value;

run('demo()');let members=run('tget().people.map(p=>p.id)');
assert(run('validate(state)'));
run('expenseForm()');
assert(els.sheet.innerHTML.includes('Payment method (optional)'));
for(let method of ['Cash','Card','Bank transfer'])assert(els.sheet.innerHTML.includes('value="'+method+'"'));
assert(els.sheet.innerHTML.includes('Not specified'));
set('et','Test payment');set('ea','100.25');set('ep',members[1]);set('ec','Food');set('em','equal');checked=members;
for(let method of ['','Cash','Card','Bank transfer']){
  run('expenseForm()');set('eMethod',method);
  run("saveExpense('')");assert.equal(run('tget().expenses.at(-1).paymentMethod'),method);
  if(method)assert(els.main.innerHTML.includes(method));
}
let eid=run('tget().expenses.at(-1).id');
run('expenseForm("'+eid+'")');assert(els.sheet.innerHTML.includes('value="Bank transfer" selected'));
set('eMethod','Card');set('ePayd','2027-01-22');set('ePayt','14:30:45');run('saveExpense("'+eid+'")');
assert.equal(run('tget().expenses.at(-1).paymentMethod'),'Card');
run('expenseForm("'+eid+'")');set('eMethod','');run('saveExpense("'+eid+'")');
assert.equal(run('tget().expenses.at(-1).paymentMethod'),'');
run('settleForm()');assert(els.sheet.innerHTML.includes('id="sMethod"'));
set('sf',members[0]);set('st',members[1]);set('sa','4.50');set('sMethod','Bank transfer');run('saveSettlement()');
assert.equal(run('tget().settlements[0].paymentMethod'),'Bank transfer');
assert(els.main.innerHTML.includes('Bank transfer'));
assert(run('validate(JSON.parse(JSON.stringify(state)))'));
run('tget().expenses[0].paymentMethod="Invalid"');assert(!run('validate(state)'));
run('delete tget().expenses[0].paymentMethod');assert(run('validate(state)'));
assert.equal(run('sum(Object.values(totals(tget())))'),0);
console.log('PASS: optional method, 3 options, edit and clear, settlement, legacy backup, validation and balances');
