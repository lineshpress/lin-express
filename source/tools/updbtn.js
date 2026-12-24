// Tests updating: Help > Offline > "Check for updates", the bar when a new version is ready, its name and what it says is new. Needs the site served from the repository root: python3 -m http.server 8765.
// Temporarily rewrites index.html, sw.js and news.json to fake new versions, and restores them.
const {chromium,devices}=require('playwright');const fs=require('fs'),path=require('path'),os=require('os');
const R=path.join(__dirname,'..','..'),FI=['index.html','sw.js','news.json'].map(f=>path.join(R,f)),BK=FI.map(f=>fs.readFileSync(f,'utf8'));
const V0=/lin-express-([0-9a-f]+)/.exec(BK[1])[1];
// a made-up list on top of the real one: names far above any real one
const L0=JSON.parse(BK[2]),big=n=>({v:n,date:'2030-01-01',big:true,title:['Big '+n,'大 '+n],cards:[{pic:'themes',h:['Card '+n,'卡'],p:['Words '+n,'字'],go:'themes',b:['Try it','试试']}]}),small=n=>({v:n,date:'2030-01-02',items:[['fixed',['Small '+n,'小']]]});let L=L0,at=Math.ceil(Date.now()/1000);
const publish=(v,{page=true,sw=true,add}={})=>{if(add)L=[add,...L];const h=BK[0].replace(/(<script id="newsd"[^>]*>)([\s\S]*?)(<\/script>)/,(_,a,j,z)=>a+JSON.stringify({...JSON.parse(j),list:L}).replace(/<\//g,'<\\/')+z);
 if(page)fs.writeFileSync(FI[0],h.split(V0).join(v));if(sw)fs.writeFileSync(FI[1],BK[1].split(V0).join(v));fs.writeFileSync(FI[2],JSON.stringify(L));
 // the test server compares file times in whole seconds: two releases within one second would look like the same file
 at+=2;FI.forEach(f=>fs.utimesSync(f,at,at))};
const restore=()=>FI.forEach((f,i)=>fs.writeFileSync(f,BK[i]));
const bad=[],ok=(c,m)=>{console.log((c?'✓ ':'✗ ')+m);if(!c)bad.push(m)};
(async()=>{const b=await chromium.launch();const c=await b.newContext({...devices['iPhone 13'],deviceScaleFactor:1});const p=await c.newPage();const errs=[];p.on('pageerror',e=>errs.push(e.message));
 const st=()=>p.locator('#updst').innerText(),appv=()=>p.evaluate(()=>/APPV='([0-9a-f]+)'/.exec(document.documentElement.outerHTML)[1]);
 const open=async()=>{await p.click('#t-help');await p.click('[data-h=offline]');await p.waitForTimeout(300)};
 const seen=q=>p.locator(q).isVisible(),txt=async q=>(await p.innerText(q)).replace(/\u00a0/g,' '),back=async()=>{if(await seen('#npage'))await p.click('#npage [data-x]')},
  fetchNew=(skip)=>p.evaluate(async skip=>{const r=await navigator.serviceWorker.getRegistration();await r.update();await new Promise(ok=>{const go=()=>{const w=r.waiting;if(w){if(skip)w.postMessage('skip');ok()}else setTimeout(go,200)};go()})},skip);
 // waits for what should happen, not for a time: a version on the screen, or words in the answer
 const press=async want=>{await p.click('#updchk');await p.waitForFunction(w=>window.LX&&(/^abc/.test(w)?document.documentElement.outerHTML.includes("APPV='"+w):document.getElementById('updst').textContent.includes(w)),want,{timeout:20000}).catch(()=>{});await p.waitForTimeout(300)};
 await p.goto('http://localhost:8765/');await p.waitForTimeout(800);
 await Promise.all([p.waitForNavigation().catch(()=>{}),p.click('#sugo')]);await p.waitForTimeout(1500);await p.evaluate(()=>navigator.serviceWorker.ready);await p.waitForTimeout(500);
 await open();ok((await st()).includes(`You have Beta ${L0[0].v} (${V0})`),'shows the name and version: '+await st());
 await press('latest');ok((await st()).includes('latest'),'A latest: '+await st());
 // B: new version published; the button updates to it and the page of a big one opens
 publish('abc0000001',{add:big('90.1')});await press('abc0000001');ok(await appv()==='abc0000001','B updated: page is '+await appv());ok(await seen('#npage')&&/Big 90\.1/.test(await txt('#npage')),'B What’s new opened by itself');await back();
 // C: the user's case: a new version took over in the background while the old page stayed on screen
 publish('abc0000002',{add:small('90.1.1')});
 await fetchNew(true);
 await p.waitForSelector('#updbar:not([hidden])').catch(()=>{});ok(await appv()==='abc0000001','C old page still on screen');ok(await p.locator('#updbar').isVisible(),'C update bar offered');ok(/Beta 90\.1\.1 is ready/.test(await txt('#updbar')),'C with the name: '+(await txt('#updbar')).replace(/\n/g,' | '));
 await open();await press('abc0000002');ok(await appv()==='abc0000002','C check reopened the new version: '+await appv());ok(await seen('#nline')&&!await seen('#npage'),'C a small one: one line');
 await open();ok((await st()).includes('Updated to Beta 90.1.1 (abc0000002)'),'C says: '+await st());
 // D: the server still hands out the old page with the new version number (GitHub's cache): no loop, a clear message
 publish('abc0000003',{page:false});
 await open();await press('still being put online');ok(await appv()==='abc0000002','D stayed on the working version');
 await open();ok(/still being put online/.test(await st()),'D says: '+await st());
 // E: page catches up -> works; update() stuck -> fresh copy
 publish('abc0000004');await p.evaluate(()=>{ServiceWorkerRegistration.prototype.update=()=>Promise.reject(new Error('stuck'))});
 await open();await press('abc0000004');ok(await appv()==='abc0000004','E fresh copy: '+await appv());
 // F offline
 await c.setOffline(true);await open();await p.click('#updchk');await p.waitForTimeout(400);ok((await st()).includes('offline'),'F offline: '+await st());
 await c.setOffline(false);
 // G: a big one waits: the bar has its name, shows what is new before updating (words only), and Update opens the page after
 publish('abc0000005',{add:big('91.0')});await p.reload();await p.waitForFunction(()=>window.LX,null,{timeout:30000});await fetchNew();await p.waitForSelector('#updbar:not([hidden])');ok(/Beta 91\.0 is ready/.test(await txt('#updbar'))&&await appv()==='abc0000004','G waiting: '+(await txt('#updbar')).replace(/\n/g,' | '));
 await p.click('#updnews');ok(/Words 91\.0/.test(await txt('#npage'))&&!/90\.1/.test(await txt('#npage'))&&await p.locator('#npage .pc,#npage [data-go]').count()===0,'G what is new, before updating');await p.keyboard.press('Escape');ok(await seen('#updbar')&&!await seen('#npage'),'G closed again, still offered');
 await p.click('#updnews');await Promise.all([p.waitForNavigation(),p.click('#npage [data-upd]')]);await p.waitForFunction(()=>window.LX,null,{timeout:30000});ok(await appv()==='abc0000005'&&await seen('#npage')&&/Big 91\.0/.test(await txt('#npage'))&&await seen('#npage .pc'),'G Update opens the page');await back();ok(!await seen('#updbar'),'G nothing left to update');
 // H: the update came in without a tap (the app was closed): a card
 publish('abc0000006',{add:big('92.0')});await fetchNew(true);await p.waitForTimeout(800);await p.goto('about:blank');await p.goto('http://localhost:8765/');await p.waitForFunction(()=>window.LX,null,{timeout:30000});ok(await appv()==='abc0000006'&&await seen('#ncard')&&!await seen('#npage')&&/Beta 92\.0/.test(await txt('#ncard')),'H a card');
 // I: only the data changed, same name: the plain words, no list
 publish('abc0000007');await fetchNew();await p.waitForSelector('#updbar:not([hidden])');ok(/A new version of Lin Express is ready/.test(await txt('#updbar'))&&!await seen('#updnews'),'I same name');
 // J: a release is taken back while it waits: the bar does not keep its name
 publish('abc0000008',{add:big('93.0')});await fetchNew();await p.waitForFunction(()=>/Beta.93\.0/.test(document.getElementById('updbar').textContent),null,{timeout:8000}).catch(()=>{});ok(/Beta 93\.0 is ready/.test(await txt('#updbar')),'J waiting: '+(await txt('#updbar')).replace(/\n/g,' | '));
 L=L.slice(1);publish('abc0000009');await p.evaluate(async()=>{const r=await navigator.serviceWorker.getRegistration(),o=r.waiting;await r.update();for(let i=0;i<60&&(!r.waiting||r.waiting===o);i++)await new Promise(f=>setTimeout(f,100))});await p.waitForTimeout(500);ok(!/93/.test(await txt('#updbar'))&&!await seen('#updnews'),'J taken back: '+(await txt('#updbar')).replace(/\n/g,' | '));
 console.log('ERR',errs);await b.close();restore();process.exit(bad.length||errs.length?1:0)})().catch(e=>{restore();console.error(e);process.exit(1)});
