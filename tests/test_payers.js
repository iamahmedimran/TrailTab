const fs=require('fs'),vm=require('vm'),assert=require('assert');
const src=fs.readFileSync(__dirname+'/../assets/index.html','utf8').split('<script>')[1].split('</script>')[0];
const els={},storage={};let checked=[],share={};
const doc={getElementById:id=>els[id]||(els[id]={style:{},classList:{add(){},remove(){}}}),querySelectorAll:s=>s.includes('checkbox')?checked.map(id=>({dataset:{id}})):[],querySelector:s=>({value:share[s.match(/"([^"]+)"/)[1]]})};
const ctx={console,Date,Math,JSON,setTimeout:()=>0,clearTimeout:()=>{},window:{scrollTo:()=>{}},confirm:()=>true,document:doc,localStorage:{getItem:k=>storage[k],setItem:(k,v)=>storage[k]=v}};
vm.createContext(ctx);vm.runInContext(src,ctx);let run=s=>vm.runInContext(s,ctx);
run('demo()');let people=run('tget().people.map(p=>p.id)');
run('expenseForm()');assert(els.sheet.innerHTML.includes('Paid by — choose any trip member'));assert(els.sheet.innerHTML.includes('Nila'));assert(els.sheet.innerHTML.includes('Arif'));
function set(id,value){doc.getElementById(id).value=value}
set('et','Hotel by Arif');set('ea','30.01');set('ed','2027-01-01');set('ep',people[2]);set('ec','Stay');set('em','equal');checked=[people[0],people[1]];
run("saveExpense('')");assert.equal(run('tget().expenses.at(-1).payer'),people[2]);assert.equal(run('sum(Object.values(tget().expenses.at(-1).shares))'),3001);assert.equal(run('sum(Object.values(totals(tget())))'),0);
assert(els.main.innerHTML.includes('Paid by: Arif'));run("payerFilter=tget().people[2].id;render()");assert(els.main.innerHTML.includes('Hotel by Arif'));assert(!els.main.innerHTML.includes('Bus tickets'));
set('tn','Kuwait');set('td','Kuwait City');set('dt','2027-01-01');set('tc','KWD');set('tb','100.125');set('me','Me');set('people','Nila, Arif');run('saveTrip(false)');assert.equal(run('tget().budget'),100125);assert.equal(run("money(tget().budget,'KWD')"),'KWD 100.125');
people=run('tget().people.map(p=>p.id)');set('et','Coffee');set('ea','1.005');set('ep',people[1]);set('ec','Food');set('em','custom');checked=people;share={[people[0]]:'0.100',[people[1]]:'0.400',[people[2]]:'0.505'};
run("saveExpense('')");assert.equal(run('tget().expenses[0].amount'),1005);assert.equal(run('sum(Object.values(tget().expenses[0].shares))'),1005);assert.equal(run('sum(Object.values(totals(tget())))'),0);
assert.equal(run("money(1000,'VND')"),'VND 1,000');assert.equal(run("money(12345,'BDT')"),'BDT 123.45');assert.equal(run("Number.isNaN(cents('1.1','KRW'))"),true);
assert.equal(run('validate(state)'),true);assert.equal(run('CUR.length'),120);assert.equal(run('new Set(CUR).size'),120);run('tripForm()');assert(els.sheet.innerHTML.includes('value="KWD"'));assert(els.sheet.innerHTML.includes('value="VND"'));console.log('PASS: any member can pay, payer may be excluded from split, payer filter, existing BDT values, three-decimal KWD, whole-unit VND/KRW, 120 unique currency choices, restore validation');
