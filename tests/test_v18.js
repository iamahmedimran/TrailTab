const fs=require('fs'),vm=require('vm'),assert=require('assert');
const src=fs.readFileSync(__dirname+'/../assets/index.html','utf8').split('<script>')[1].split('</script>')[0];
const els={},storage={};const ctx={console,Date,Math,JSON,setTimeout:()=>0,clearTimeout:()=>{},window:{scrollTo:()=>{}},confirm:()=>true,document:{getElementById:id=>els[id]||(els[id]={style:{},classList:{add(){},remove(){}}}),querySelectorAll:()=>[],querySelector:()=>null},localStorage:{getItem:k=>storage[k],setItem:(k,v)=>storage[k]=v}};
vm.createContext(ctx);vm.runInContext(src,ctx);
function run(s){return vm.runInContext(s,ctx)}
assert.equal(run("JSON.stringify(percentageShares(100000,['a','b'],['60','40']))"),'{"a":60000,"b":40000}');
assert.equal(run("JSON.stringify(percentageShares(1,['a','b'],['50','50']))"),'{"a":1,"b":0}');
assert.throws(()=>run("percentageShares(100,['a','b'],['60','30'])"));
assert.throws(()=>run("percentageShares(100,['a','b'],['-10','110'])"));
assert.throws(()=>run("percentageShares(100,['a','b'],['','100'])"));
run('demo()');run("tget().settlements.push({...debts(tget())[0],id:uid(),date:today()})");assert(run('balancesView(tget())').includes('payment-row'));assert(run('balancesView(tget())').includes('payment-right'));run('tripForm()');assert(els.sheet.innerHTML.includes('currencySearch'));console.log('PASS: percentage allocation, rounding, invalid percentages, payment layout markup and currency search field');
