const fs=require('fs'),vm=require('vm'),assert=require('assert');
const src=fs.readFileSync(__dirname+'/../assets/index.html','utf8').split('<script>')[1].split('</script>')[0];
const els={},storage={};let checked=[];let now=Date.parse('2027-01-22T08:30:45Z');
class DeviceDate extends Date{constructor(...a){super(...(a.length?a:[now]))}static now(){return now}}
const doc={getElementById:id=>els[id]||(els[id]={style:{},classList:{add(){},remove(){}}}),querySelectorAll:s=>s.includes('checkbox')?checked.map(id=>({dataset:{id}})):[],querySelector:()=>null};
const ctx={console,Date:DeviceDate,Math,JSON,setTimeout:()=>0,clearTimeout:()=>{},window:{scrollTo:()=>{}},confirm:()=>true,document:doc,localStorage:{getItem:k=>storage[k],setItem:(k,v)=>storage[k]=v}};
vm.createContext(ctx);vm.runInContext(src,ctx);const run=s=>vm.runInContext(s,ctx),set=(id,value)=>doc.getElementById(id).value=value;
assert.equal(run('deviceStamp().date'),'2027-01-22');assert.equal(run('deviceStamp().time'),'14:30:45');assert.equal(run('deviceStamp().utcOffset'),'+06:00');
run('demo()');let members=run('tget().people.map(p=>p.id)');
run('expenseForm()');assert(els.sheet.innerHTML.includes('id="ePayt" type="time" step="1" value="14:30:45"'));
now+=65000;set('et','Timed expense');set('ea','100.25');set('ep',members[1]);set('ec','Food');set('em','equal');checked=members;
run("saveExpense('')");assert.equal(run('tget().expenses.at(-1).time'),'14:31:50');assert.equal(run('tget().expenses.at(-1).utcOffset'),'+06:00');assert(els.main.innerHTML.includes('14:31:50 (UTC+06:00)'));
let eid=run('tget().expenses.at(-1).id');run('expenseForm("'+eid+'")');set('ePayd','2027-01-20');set('ePayt','09:15');run('paymentAuto=false');run('saveExpense("'+eid+'")');assert.equal(run('tget().expenses.at(-1).time'),'09:15:00');assert.equal(run('tget().expenses.at(-1).date'),'2027-01-20');
run('settleForm()');set('sf',members[0]);set('st',members[1]);set('sa','4.50');now+=3000;run('saveSettlement()');assert.equal(run('tget().settlements[0].time'),'14:31:53');assert(els.main.innerHTML.includes('14:31:53 (UTC+06:00)'));
run('delete tget().expenses[0].time;delete tget().expenses[0].utcOffset;');assert(run('paymentLabel(tget().expenses[0])').includes('Time not recorded'));assert.equal(run('validate(state)'),true);
assert.equal(run('sum(Object.values(totals(tget())))'),0);
console.log('PASS: device date/time, +06:00 timezone, auto timestamp at save, manual historic entry, settlement timestamps, old records and balance conservation');
