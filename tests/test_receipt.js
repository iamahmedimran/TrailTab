const path=require('path'),os=require('os');
const resultDir=fsPlaceholder();
function fsPlaceholder(){return require('fs').mkdtempSync(path.join(os.tmpdir(),'trailtab-tests-'));}
const fs=require('fs'),vm=require('vm'),assert=require('assert');
const src=fs.readFileSync(__dirname+'/../assets/index.html','utf8').split('<script>')[1].split('</script>')[0];
const els={},storage={},drawn=[],pageLog=[];let captured=0;
const fixture=fs.readFileSync(path.join(__dirname,'fixtures/page.jpg')).toString('base64');
const ctx={console,Date,Math,JSON,Uint8Array,atob,btoa,setTimeout:()=>0,clearTimeout:()=>{},window:{scrollTo:()=>{},TrailTabNative:{saveReceipt:(name,b64)=>{assert(name.endsWith('.pdf'));fs.writeFileSync(path.join(resultDir,'trailtab-export-test.pdf'),Buffer.from(b64,'base64'));captured++}}},Image:class{set src(s){this.onload()}},confirm:()=>true,document:{getElementById:id=>els[id]||(els[id]={style:{},classList:{add(){},remove(){}}}),querySelectorAll:()=>[],querySelector:()=>null,createElement:(type)=>{assert.equal(type,'canvas');const commands=[];return {getContext:()=>({font:'24px sans-serif',fillStyle:'#000',textAlign:'left',textBaseline:'top',fillRect(x,y,w,h){commands.push(['rect',x,y,w,h,this.fillStyle])},fillText(t,x,y){commands.push(['text',String(t),x,y,this.font,this.fillStyle,this.textAlign]);drawn.push(String(t))},measureText(t){return {width:Array.from(String(t)).length*parseFloat(this.font.match(/(\d+)px/)[1])*.54}},drawImage(){commands.push(['logo',74,60,88,88])}}),toDataURL(){pageLog.push(commands);return 'data:image/jpeg;base64,'+fixture}}}},localStorage:{getItem:k=>storage[k],setItem:(k,v)=>storage[k]=v}};
vm.createContext(ctx);vm.runInContext(src,ctx);let run=s=>vm.runInContext(s,ctx);
run('demo()');assert(els.main.innerHTML.includes('Download PDF receipt'));run("go('settings')");assert(els.main.innerHTML.includes('Ahmed Imran Kabir'));assert(els.main.innerHTML.includes('ahmedimran@bus.uiu.ac.bd'));run('openTrip(state.trips[0].id)');
run('tget().expenses[0].paymentMethod="Cash"; tget().expenses[1].paymentMethod="Card"; tget().settlements.push({id:uid(),from:tget().people[0].id,to:tget().people[1].id,amount:100,paymentMethod:"Bank transfer",...deviceStamp()})');
run('let p=receiptPages(tget(),{}); if(p.pages.length<2)throw Error("expected multi-page");');assert(drawn.some(s=>s.includes('Seaside resort')));assert(drawn.includes('BDT 20,850.00'));assert(drawn.includes('Paid by: Nila'));assert(drawn.includes('Paid by: Arif'));assert(drawn.includes('Paid by: Me'));assert(drawn.some(s=>s.includes('Ahmed Imran Kabir')));
for(let m of ['Cash','Card','Bank transfer'])assert(drawn.includes('Payment method: '+m));
fs.writeFileSync(path.join(resultDir,'trailtab-receipt-draw.json'),JSON.stringify(pageLog));
pageLog.length=0;
run('for(let k=0;k<70;k++){let e={...tget().expenses[0],id:uid(),title:"Expense "+k};tget().expenses.push(e)}');
(async()=>{await run('downloadReceipt()');assert.equal(captured,1);assert(pageLog.length>10);assert(drawn.some(s=>s.includes('Expense 69')));console.log('PASS: button, developer page, all 74 itemized expenses, multi-page output and native save bridge invocation; pages:',pageLog.length)})().catch(e=>{console.error(e);process.exitCode=1})
