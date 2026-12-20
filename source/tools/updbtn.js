// Tests Help > Offline > "Check for updates". Needs the site served from the repository root: python3 -m http.server 8765.
// Temporarily rewrites index.html and sw.js to fake new versions, and restores them.
const {chromium,devices}=require('playwright');const fs=require('fs'),path=require('path'),os=require('os');
const R=path.join(__dirname,'..','..'),FI=['index.html','sw.js'].map(f=>path.join(R,f)),BK=FI.map(f=>fs.readFileSync(f,'utf8'));
const V0=/lin-express-([0-9a-f]+)/.exec(BK[1])[1];
const publish=(v,{page=true,sw=true}={})=>{if(page)fs.writeFileSync(FI[0],BK[0].split(V0).join(v));if(sw)fs.writeFileSync(FI[1],BK[1].split(V0).join(v))};
const restore=()=>FI.forEach((f,i)=>fs.writeFileSync(f,BK[i]));
const bad=[],ok=(c,m)=>{console.log((c?'✓ ':'✗ ')+m);if(!c)bad.push(m)};
(async()=>{const b=await chromium.launch();const c=await b.newContext({...devices['iPhone 13'],deviceScaleFactor:1});const p=await c.newPage();const errs=[];p.on('pageerror',e=>errs.push(e.message));
 const st=()=>p.locator('#updst').innerText(),appv=()=>p.evaluate(()=>/APPV='([0-9a-f]+)'/.exec(document.documentElement.outerHTML)[1]);
 const open=async()=>{await p.click('#t-help');await p.click('[data-h=offline]');await p.waitForTimeout(300)};
 const press=async(wait=2500)=>{await p.click('#updchk');await p.waitForTimeout(wait);await p.waitForLoadState().catch(()=>{});await p.waitForTimeout(800)};
 await p.goto('http://localhost:8765/');await p.waitForTimeout(800);
 await Promise.all([p.waitForNavigation().catch(()=>{}),p.click('#sugo')]);await p.waitForTimeout(1500);await p.evaluate(()=>navigator.serviceWorker.ready);await p.waitForTimeout(500);
 await open();ok((await st()).includes(V0),'shows version: '+await st());
 await press(1200);ok((await st()).includes('latest'),'A latest: '+await st());
 // B: new version published
 publish('abc0000001');await press(4000);ok(await appv()==='abc0000001','B updated: page is '+await appv());
 // C: the user's case: a new version took over in the background while the old page stayed on screen
 publish('abc0000002');
 await p.evaluate(async()=>{const r=await navigator.serviceWorker.getRegistration();await r.update();await new Promise(ok=>{const go=()=>{const w=r.waiting;if(w){w.postMessage('skip');ok()}else setTimeout(go,200)};go()})});
 await p.waitForTimeout(1500);ok(await appv()==='abc0000001','C old page still on screen');ok(await p.locator('#updbar').isVisible(),'C update bar offered');
 await open();await press(2500);ok(await appv()==='abc0000002','C check reopened the new version: '+await appv());
 await open();ok((await st()).includes('Updated to version abc0000002'),'C says: '+await st());
 // D: the server still hands out the old page with the new version number (GitHub's cache): no loop, a clear message
 publish('abc0000003',{page:false});
 await open();await press(6000);ok(await appv()==='abc0000002','D stayed on the working version');
 await open();ok(/still being put online/.test(await st()),'D says: '+await st());
 // E: page catches up -> works; update() stuck -> fresh copy
 publish('abc0000004');await p.evaluate(()=>{ServiceWorkerRegistration.prototype.update=()=>Promise.reject(new Error('stuck'))});
 await open();await press(5000);ok(await appv()==='abc0000004','E fresh copy: '+await appv());
 // F offline
 await c.setOffline(true);await open();await p.click('#updchk');await p.waitForTimeout(400);ok((await st()).includes('offline'),'F offline: '+await st());
 console.log('ERR',errs);await b.close();restore();process.exit(bad.length||errs.length?1:0)})().catch(e=>{restore();console.error(e);process.exit(1)});
