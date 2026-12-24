const {chromium,devices}=require('playwright');
(async()=>{const b=await chromium.launch();const c=await b.newContext({...devices['iPhone 13'],colorScheme:'dark'});const p=await c.newPage();await p.addInitScript(()=>{try{if(!localStorage.getItem("lin-setup")){localStorage.setItem("lin-setup","1");localStorage.setItem("lin-news","off");localStorage.setItem("lin-intro","none")}}catch(e){}});
const errs=[];p.on('pageerror',e=>errs.push(e.message));
await p.goto('file://'+require('path').resolve(__dirname,'../build/lin-express.html'));await p.waitForTimeout(400);
await p.fill('#from','Nangui');await p.waitForTimeout(200);await p.keyboard.press('Enter');await p.waitForTimeout(300);
await p.fill('#to','市民中心');await p.waitForTimeout(200);await p.keyboard.press('Enter');await p.waitForTimeout(400);
await p.screenshot({path:process.argv[2]+'/p1.png'});
await p.evaluate(()=>window.scrollTo(0,1400));await p.waitForTimeout(100);await p.screenshot({path:process.argv[2]+'/p2.png'});
await p.locator('#mapwrap').scrollIntoViewIfNeeded();await p.screenshot({path:process.argv[2]+'/p3.png'});
for(const t of ['lines','maps','rail']){await p.evaluate(()=>window.scrollTo(0,0));await p.click('#t-'+t);await p.waitForTimeout(300);await p.screenshot({path:process.argv[2]+'/p_'+t+'.png'});}
const ov=await p.evaluate(()=>document.documentElement.scrollWidth);console.log('scrollWidth',ov,'ERR',errs);await b.close()})();
