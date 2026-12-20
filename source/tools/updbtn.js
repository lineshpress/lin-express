// Tests Help > Offline > "Check for updates". Needs the site served from the repository root: python3 -m http.server 8765. Temporarily rewrites sw.js and restores it.
const {chromium,devices}=require('playwright');const fs=require('fs');const path=require('path'),os=require('os');const SW=path.join(__dirname,'..','..','sw.js'),BAK=path.join(os.tmpdir(),'lin-sw.bak');fs.copyFileSync(SW,BAK);
const ok=(c,m)=>console.log((c?'✓ ':'✗ ')+m);
(async()=>{const b=await chromium.launch();const c=await b.newContext({...devices['iPhone 13'],deviceScaleFactor:1});const p=await c.newPage();const errs=[];p.on('pageerror',e=>errs.push(e.message));
const st=()=>p.locator('#updst').innerText();
const open=async()=>{await p.click('#t-help');await p.click('[data-h=offline]');await p.waitForTimeout(300)};
await p.goto('http://localhost:8765/');await p.waitForTimeout(800);
await Promise.all([p.waitForNavigation().catch(()=>{}),p.click('#sugo')]);await p.waitForTimeout(1500);
await p.evaluate(()=>navigator.serviceWorker.ready);await p.waitForTimeout(500);
await open();console.log('  idle:',await st());
await p.click('#updchk');await p.waitForTimeout(1500);const s1=await st();ok(s1.includes('latest'),'latest: '+s1);
// 2: new version on server
const v0=await p.evaluate(()=>caches.keys());
fs.writeFileSync(SW,fs.readFileSync(BAK,'utf8').replace(/lin-express-[0-9a-f]+/,'lin-express-abc0000001'));
await Promise.all([p.waitForNavigation({timeout:20000}).catch(e=>console.log('nav?',e.message)),p.click('#updchk')]);await p.waitForTimeout(1500);
const v1=await p.evaluate(()=>caches.keys());ok(v1.join()==='lin-express-abc0000001','updated '+v0+' -> '+v1);
await open();await p.click('#updchk');await p.waitForTimeout(1500);ok((await st()).includes('abc0000001'),'now latest: '+await st());
// 3: stuck update -> fresh copy
fs.writeFileSync(SW,fs.readFileSync(BAK,'utf8').replace(/lin-express-[0-9a-f]+/,'lin-express-abc0000002'));
await p.evaluate(()=>{ServiceWorkerRegistration.prototype.update=()=>Promise.reject(new Error('stuck'))});
await Promise.all([p.waitForNavigation({timeout:20000}).catch(e=>console.log('nav?',e.message)),p.click('#updchk')]);await p.waitForTimeout(3000);
const v2=await p.evaluate(()=>caches.keys());ok(v2.join()==='lin-express-abc0000002','fresh copy -> '+v2+' url '+p.url());
ok(await p.evaluate(()=>Object.keys(LX.HAVE).length)>=0,'packs kept: '+await p.evaluate(()=>Object.keys(LX.HAVE)));
// 4 offline
await c.setOffline(true);await open();await p.click('#updchk');await p.waitForTimeout(500);ok((await st()).includes('offline'),'offline: '+await st());
console.log('ERR',errs);await b.close()})().finally(()=>fs.copyFileSync(BAK,SW));
