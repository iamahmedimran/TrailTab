const fs=require('fs'),vm=require('vm'),assert=require('assert');
const src=fs.readFileSync(__dirname+'/../assets/index.html','utf8').split('<script>')[1].split('</script>')[0];
const els={},storage={};const ctx={console,Date,Math,JSON,setTimeout:()=>0,clearTimeout:()=>{},window:{scrollTo:()=>{}},confirm:()=>true,document:{getElementById:id=>els[id]||(els[id]={style:{},classList:{add(){},remove(){}}}),querySelectorAll:()=>[],querySelector:()=>null},localStorage:{getItem:k=>storage[k],setItem:(k,v)=>storage[k]=v}};
vm.createContext(ctx);vm.runInContext(src,ctx);
function run(s){return vm.runInContext(s,ctx)}
run('demo()');assert.equal(run('sum(tget().expenses.map(e=>e.amount))'),2085000);assert.equal(run('sum(Object.values(totals(tget())))'),0);
assert.equal(run('validate(state)'),true);assert.equal(run('debts(tget()).length'),2);
run("let before=totals(tget());let pay=debts(tget())[0];tget().settlements.push({...pay,id:uid(),date:today()});let after=totals(tget());if(after[pay.from]!==before[pay.from]+pay.amount||after[pay.to]!==before[pay.to]-pay.amount)throw Error('payment math');");
assert.equal(run('sum(Object.values(totals(tget())))'),0);
run("let x=tget(); x.expenses.push({id:uid(),title:'Coffee',amount:10001,date:today(),payer:x.people[0].id,category:'Food',method:'equal',shares:Object.fromEntries(x.people.map((p,i)=>[p.id,3333+(i<2?1:0)]))});save();");
assert.equal(run('validate(state)'),true);assert.equal(run('sum(Object.values(totals(tget())))'),0);assert.equal(run('JSON.parse(localStorage.getItem(KEY)).trips[0].expenses.length'),5);
assert.equal(run('validate({trips:[{id:"x"}]})'),false);
run("tab='insights';render()");assert(els.main.innerHTML.includes('Spending breakdown'));run("tab='balances';render()");assert(els.main.innerHTML.includes('Member balances'));
console.log('PASS: expense totals, exact share conservation, settlement direction, persistence and restore validation, rendering functions');
