const path=require('path'),os=require('os');
const resultDir=fsPlaceholder();
function fsPlaceholder(){return require('fs').mkdtempSync(path.join(os.tmpdir(),'trailtab-tests-'));}
const fs=require('fs'),vm=require('vm'),assert=require('assert');
const src=fs.readFileSync(__dirname+'/../assets/index.html','utf8').split('<script>')[1].split('</script>')[0];
const els={},storage={},drawn=[],pageLog=[];let captured=0;
const fixture=fs.readFileSync(path.join(__dirname,'fixtures/page.jpg')).toString('base64');
const ctx={console,Date,Math,JSON,Uint8Array,atob,btoa,setTimeout:()=>0,clearTimeout:()=>{},window:{scrollTo:()=>{},TrailTabNative:{saveReceipt:(name,b64)=>{assert(name.endsWith('.pdf'));fs.writeFileSync(path.join(resultDir,'trailtab-export-test.pdf'),Buffer.from(b64,'base64'));captured++}}},Image:class{set src(s){this.onload()}},confirm:()=>true,document:{getElementById:id=>els[id]||(els[id]={style:{},classList:{add(){},remove(){}}}),querySelectorAll:()=>[],querySelector:()=>null,createElement:(type)=>{assert.equal(type,'canvas');const commands=[];return {getContext:()=>({font:'24px sans-serif',fillStyle:'#000',textAlign:'left',textBaseline:'top',fillRect(x,y,w,h){commands.push(['rect',x,y,w,h,this.fillStyle])},fillText(t,x,y){commands.push(['text',String(t),x,y,this.font,this.fillStyle,this.textAlign]);drawn.push(String(t))},measureText(t){return {width:Array.from(String(t)).length*parseFloat(this.font.match(/(\d+)px/)[1])*.54}},drawImage(){commands.push(['logo',74,60,88,88])}}),toDataURL(){pageLog.push(commands);return 'data:image/jpeg;base64,'+fixture}}}},localStorage:{getItem:k=>storage[k],setItem:(k,v)=>storage[k]=v}};
vm.createContext(ctx);vm.runInContext(src,ctx);let run=s=>vm.runInContext(s,ctx);

run('demo()');
assert.equal((els.main.innerHTML.match(/Download PDF/g)||[]).length,1);
assert(run('completePages(tget(),{}).pages.length')>=2);
assert(drawn.includes('01  /  Itemized expenses'));assert(drawn.includes('Net member balances'));assert(drawn.includes('Spending by category'));drawn.length=0;pageLog.length=0;
assert(els.main.innerHTML.includes('Download PDF'));
assert(els.main.innerHTML.includes('Download PDF'));
run('tget().expenses[0].paymentMethod="Cash";tget().expenses[1].paymentMethod="Card"');
run('tget().expenses[2].date="2026-12-20";tget().expenses[3].date="2026-12-21";');
run('tget().settlements.push({id:uid(),from:tget().people[1].id,to:tget().people[0].id,amount:10000,paymentMethod:"Bank transfer",...deviceStamp()})');
assert.equal(run('reportData(tget()).total'),2085000);
assert.equal(run('sum(reportData(tget()).methods.map(d=>d.value))'),2085000);
assert.equal(run('sum(reportData(tget()).days.map(d=>d.value))'),2085000);
assert.equal(run('sum(reportData(tget()).members.map(d=>d.paid))'),2085000);
assert.equal(run('sum(reportData(tget()).members.map(d=>d.share))'),2085000);
assert.equal(run('sum(reportData(tget()).members.map(d=>d.balance))'),0);
run('reportPages(tget(),{},"visual")');
for(let h of ['VISUAL SPENDING REPORT','Spending by category','Payment methods','Spending over time','Paid versus expense share','Net member balances','Suggested settlements'])assert(drawn.includes(h),h);
assert(drawn.includes('Budget performance'));assert(drawn.includes('Statistical overview'));assert(drawn.includes('Largest expenses and concentration'));assert(drawn.includes('Expense size distribution'));assert(els.main.innerHTML.includes('Overall Balance Sheet'));
assert(pageLog.some(p=>p.some(c=>c[0]==='rect'&&c[4]===13&&c[3]>0)));
fs.writeFileSync(path.join(resultDir,'trailtab-visual-draw.json'),JSON.stringify(pageLog));
drawn.length=0;pageLog.length=0;
run('reportPages(tget(),{},"summary")');
for(let h of ['OVERALL BALANCE SHEET','Expense name','Paid by','Payment','method','Date / time','Payment amount','Seaside resort','Cash','Card','Not','specified','BDT 20,850.00','TOTAL EXPENSES'])assert(drawn.includes(h),h);
assert(!drawn.includes('Net member balances'));
assert(!drawn.includes('Bank transfer')); // Settlement not counted as another expense.
fs.writeFileSync(path.join(resultDir,'trailtab-summary-draw.json'),JSON.stringify(pageLog));
run('for(let k=0;k<80;k++){let e={...tget().expenses[0],id:uid(),title:"Long expense "+k+" – "+ "description repeated ".repeat(4)};tget().expenses.push(e)}');
(async()=>{for(let type of ['summary','visual']){
 drawn.length=0;pageLog.length=0;
 await run('downloadReport("'+type+'")');
 assert(pageLog.length>1);
 assert(pageLog.every(p=>p.every(c=>c[0]!=='text'||c[3]<1660)));
 if(type==='summary'){assert(drawn.some(t=>t.startsWith('Long expense 79')));assert.equal(drawn.filter(t=>t==='Expense name').length,pageLog.length);}
 fs.copyFileSync(path.join(resultDir,'trailtab-export-test.pdf'),'/tmp/trailtab-'+type+'-test.pdf');
 }
 assert.equal(captured,2);
 run('tget().expenses=[];tget().settlements=[];reportPages(tget(),{},"summary");reportPages(tget(),{},"visual")');
 assert(drawn.includes('No expenses recorded.'));
 console.log('PASS: both PDF exports, totals, grouped amounts, chart marks, 84 expense rows, repeat headers and empty trip');
})().catch(e=>{console.error(e);process.exitCode=1})
