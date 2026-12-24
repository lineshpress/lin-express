const {chromium,devices}=require('playwright');
(async()=>{const b=await chromium.launch();const c=await b.newContext({...devices['iPhone 13'],colorScheme:'light',geolocation:{latitude:23.1376,longitude:113.3215},permissions:['geolocation']});const p=await c.newPage();await p.addInitScript(()=>{try{if(!localStorage.getItem("lin-setup")){localStorage.setItem("lin-setup","1");localStorage.setItem("lin-news","off");localStorage.setItem("lin-intro","none")}}catch(e){}});
const errs=[];p.on('pageerror',e=>errs.push(e.message));p.on('console',m=>{if(m.type()==='error'&&!/notices\.json/.test((m.location()||{}).url||''))errs.push(m.text())});   // the notices fetch may fail by design (not deployed yet, offline)
const D=process.argv[2];
await p.goto('file://'+require('path').resolve(__dirname,'../build/lin-express.html'));await p.waitForTimeout(400);
await p.click('[data-clr=from]');await p.click('#near');await p.waitForTimeout(800);console.log('near:',await p.locator('#nearmsg').innerText());
await p.fill('#to','gz south');await p.waitForTimeout(200);console.log('alias sug:',(await p.locator('.sug').innerText()).split('\n')[0]);
await p.fill('#to','nongjiangsuo');await p.waitForTimeout(200);console.log('pinyin sug:',(await p.locator('.sug').innerText()).split('\n')[0]);
await p.fill('#to','shenzhen airport');await p.waitForTimeout(200);await p.keyboard.press('Enter');await p.waitForTimeout(400);
await p.screenshot({path:D+'/f1.png'});
console.log((await p.locator('#res').innerText()).slice(0,400));
// favourites
await p.click('[data-clr=to]');await p.click('#fadd');await p.click('[data-l=Hotel]');await p.click('#fsv');console.log('favs:',await p.locator('#favs').innerText());await p.keyboard.press('Escape');
// easy view
await p.click('#gear');await p.click('#easybtn');await p.click('#sheet [data-done]');await p.waitForTimeout(300);await p.screenshot({path:D+'/f2.png'});
await p.click('#en');await p.waitForTimeout(200);await p.screenshot({path:D+'/f3.png'});
// guide
await p.click('[data-guide]');await p.waitForTimeout(200);await p.screenshot({path:D+'/f4.png'});
await p.click('#gn');await p.waitForTimeout(500);await p.screenshot({path:D+'/f5.png'});
await p.click('#ox');
await p.click('[data-staff]');await p.waitForTimeout(200);await p.screenshot({path:D+'/f6.png'});await p.click('#ox');
await p.click('#t-help');await p.waitForTimeout(200);await p.screenshot({path:D+'/f7.png'});
await p.reload();await p.waitForTimeout(400);console.log('easy persists:',await p.evaluate(()=>document.getElementById('easybtn').textContent+document.body.classList.contains('easy')),'favs:',await p.evaluate(()=>localStorage.getItem('lin-favs')));
console.log('W',await p.evaluate(()=>document.documentElement.scrollWidth),'ERR',errs);await b.close()})();
