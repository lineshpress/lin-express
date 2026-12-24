const {chromium}=require('playwright');
const cases=[['体育西路','福田'],['西塱','机场北'],['广州东站','罗湖'],['罗湖','深圳北站'],['赤沙','广州东站'],['深圳北站','机场'],['南沙客运港','福田'],['公园前','白云文化广场'],['赤湾','溪涌']];
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1200,height:900}});await p.addInitScript(()=>{try{if(!localStorage.getItem("lin-setup")){localStorage.setItem("lin-setup","1");localStorage.setItem("lin-news","off");localStorage.setItem("lin-intro","none")}}catch(e){}});
const errs=[];p.on('pageerror',e=>errs.push(e.message));
await p.goto('file://'+require('path').resolve(__dirname,'../build/lin-express.html'));await p.waitForTimeout(300);
for(const [a,c] of cases){
 for(const [f,v] of [['#from',a],['#to',c]]){await p.fill(f,v);await p.waitForTimeout(250);await p.keyboard.press('Enter');}
 await p.waitForTimeout(150);
 const t=await p.locator('#res').innerText();
 console.log('=== '+a+' → '+c+'\n'+t.split('\n').filter(x=>/toward|Get off|≈/i.test(x)).slice(0,12).join('\n'));
}
await p.screenshot({path:process.argv[2]+'/r1.png'});
console.log('ERR',errs);await b.close()})();
