// First visit with the service worker on: the offline save fetches the page files and every map
// preview before any full-size map, so the Maps tab's preview isn't stuck behind 2 MB of maps.
// Needs the site served from the repository root: python3 -m http.server 8765   then   node source/tools/swfirst.js
const {chromium,devices}=require('playwright');const U=process.env.U||'http://localhost:8765/';
const bad=[],ok=(c,m)=>{console.log((c?'✓ ':'✗ ')+m);if(!c)bad.push(m)};
(async()=>{const b=await chromium.launch();const c=await b.newContext({...devices['iPhone 13'],deviceScaleFactor:1});
 const log=[],t0=Date.now(),name=r=>{const u=new URL(r.url());return u.searchParams.has('v')&&u.pathname.includes('/maps/')?u.pathname.split('/').pop():null};
 c.on('request',r=>{const n=name(r);if(n)log.push([n,'start',Date.now()-t0])});
 c.on('requestfinished',r=>{const n=name(r);if(n)log.push([n,'end',Date.now()-t0])});
 // slow every map a little so overlap would show
 await c.route('**/maps/*.webp?v=*',async r=>{await new Promise(z=>setTimeout(z,r.request().url().includes('-pre.')?150:400));await r.continue()});
 const p=await c.newPage();await p.goto(U);
 await p.waitForFunction(()=>navigator.serviceWorker&&navigator.serviceWorker.controller,null,{timeout:30000}).catch(()=>{});
 await p.waitForTimeout(1000);
 const pre=log.filter(x=>/-pre\.webp$/.test(x[0])),full=log.filter(x=>!/-pre\.webp$/.test(x[0]));
 ok(pre.filter(x=>x[1]==='end').length===6&&full.filter(x=>x[1]==='end').length===6,'offline save fetched 6 previews and 6 full maps ('+log.length+' events)');
 const lastPre=Math.max(...pre.filter(x=>x[1]==='end').map(x=>x[2])),firstFull=Math.min(...full.filter(x=>x[1]==='start').map(x=>x[2]));
 ok(firstFull>=lastPre,'full maps start after every preview is saved (last preview '+lastPre+' ms, first full map '+firstFull+' ms)');
 console.log('ERR',bad);await b.close();process.exit(bad.length?1:0)})();
