// System maps tab: the small preview shows at once, the full map replaces it without moving,
// a late map never replaces a newer choice, and failures leave a clear message.
// Needs the site served from the repository root: python3 -m http.server 8765   then   node source/tools/maps.js [shots-folder]
const {chromium,devices}=require('playwright');const U=process.env.U||'http://localhost:8765/',D=process.argv[2]||'.';
const bad=[],ok=(c,m)=>{console.log((c?'✓ ':'✗ ')+m);if(!c)bad.push(m)};
const st=p=>p.evaluate(()=>{const i=document.getElementById('oimg'),l=document.getElementById('oload');
  return {src:(i.getAttribute('src')||'').split('/').pop().split('?')[0],chip:l.hidden?'':l.textContent,tf:i.style.transform,w:i.style.width}});
// hold a map file back until release() is called (or abort it)
async function hold(p,file){let release;const gate=new Promise(r=>release=r);
  await p.route('**/maps/'+file+'*',async r=>{if(r.request().url().split('?')[0].endsWith('/'+file)){await gate;await r.continue().catch(()=>{})}else await r.continue()});return ()=>release()}
async function page(b,init){const c=await b.newContext({...devices['iPhone 13'],deviceScaleFactor:1,serviceWorkers:'block'});
  await c.addInitScript(init||(()=>{}));await c.addInitScript(()=>{localStorage.setItem('lin-setup','1');localStorage.setItem('lin-news','off');localStorage.setItem('lin-intro','none')});
  const p=await c.newPage();p.errs=[];p.on('pageerror',e=>p.errs.push(e.message));return [c,p]}
const city=async(p,c)=>{await p.click('#omsel .cbtn');await p.click(`#cpop [data-cgo=${c}]`)};
(async()=>{const b=await chromium.launch();const errs=[];
 // 1. slow connection: preview within 1.5 s, zoom kept when the full map arrives
 let [c,p]=await page(b);await p.goto(U);await p.waitForTimeout(800);
 let rel=await hold(p,'gz.webp');
 const cdp=await c.newCDPSession(p);await cdp.send('Network.emulateNetworkConditions',{offline:false,latency:150,downloadThroughput:400*1024,uploadThroughput:400*1024});
 const t0=Date.now();await p.click('#t-maps');
 const seen=await p.waitForFunction(()=>{const i=document.getElementById('oimg'),l=document.getElementById('oload');return /gz-pre\.webp/.test(i.src)&&!l.hidden&&l.textContent==='Sharpening…'},null,{timeout:1500}).then(()=>true,()=>false);
 ok(seen,'preview and "Sharpening…" within 1.5 s ('+(Date.now()-t0)+' ms) '+JSON.stringify(await st(p)));
 await p.screenshot({path:D+'/maps_preview.png'});
 const z0=await st(p);await p.click('#oin');await p.click('#oin');await p.waitForTimeout(400);
 const z=await st(p);ok(parseFloat(z.w)>parseFloat(z0.w)*1.3,'zoomed into the preview: '+z0.w+' → '+z.w);rel();
 const full=await p.waitForFunction(()=>/\/gz\.webp/.test(document.getElementById('oimg').src),null,{timeout:20000}).then(()=>true,()=>false);
 await p.waitForTimeout(200);const z2=await st(p);await p.screenshot({path:D+'/maps_full.png'});
 ok(full&&z2.src==='gz.webp','full map replaces the preview: '+z2.src);ok(z2.chip==='','chip hidden after the full map: "'+z2.chip+'"');
 ok(z.tf===z2.tf&&z.w===z2.w&&z.w!=='','zoom and position kept: '+z.w+' '+z.tf+' → '+z2.w+' '+z2.tf);
 errs.push(...p.errs);await c.close();
 // 2. switching city while Guangzhou's full map is still loading
 [c,p]=await page(b);await p.goto(U);await p.waitForTimeout(800);rel=await hold(p,'gz.webp');
 await p.click('#t-maps');await p.waitForTimeout(500);await city(p,'SZ');
 await p.waitForFunction(()=>/\/sz\.webp/.test(document.getElementById('oimg').src),null,{timeout:20000}).catch(()=>{});
 rel();await p.waitForTimeout(1500);const s2=await st(p);
 ok(s2.src==='sz.webp'&&s2.chip==='','late Guangzhou map does not replace Shenzhen: '+JSON.stringify(s2));
 errs.push(...p.errs);await c.close();
 // 3. the full map fails: the preview stays with the message
 [c,p]=await page(b);await p.goto(U);await p.waitForTimeout(800);await p.route('**/maps/gz.webp*',r=>r.request().url().split('?')[0].endsWith('/gz.webp')?r.abort():r.continue());
 await p.click('#t-maps');await p.waitForTimeout(1500);const s3=await st(p);await p.screenshot({path:D+'/maps_fail.png'});
 ok(s3.src==='gz-pre.webp'&&/Could not load/.test(s3.chip),'failed full map keeps the preview and says so: '+JSON.stringify(s3));
 await p.unroute('**/maps/gz.webp*');await city(p,'GZ');
 const s3b=await p.waitForFunction(()=>/\/gz\.webp/.test(document.getElementById('oimg').src),null,{timeout:10000}).then(()=>true,()=>false);
 ok(s3b&&(await st(p)).chip==='','tapping the city again retries the full map: '+JSON.stringify(await st(p)));
 errs.push(...p.errs);await c.close();
 // 4. "save maps" off: a downloaded city's map comes from the network (preview, then full), and offline says it can't load
 [c,p]=await page(b,()=>localStorage.setItem('lin-nomaps','1'));await p.goto(U);await p.waitForTimeout(800);
 await p.evaluate(async()=>{await LX.IDB.put(await (await fetch('packs/WH.json')).json())});await p.reload();await p.waitForTimeout(1200);
 await p.click('#t-maps');await city(p,'WH');
 await p.waitForFunction(()=>/\/wuhan\.webp/.test(document.getElementById('oimg').src),null,{timeout:20000}).catch(()=>{});
 const s4=await st(p);ok(s4.src==='wuhan.webp'&&s4.chip==='','maps not saved: Wuhan map loads from the internet: '+JSON.stringify(s4));
 errs.push(...p.errs);await c.close();
 // a city saved before maps were WebP: its saved meta still names wuhan.jpg, which is no longer published
 [c,p]=await page(b,()=>localStorage.setItem('lin-nomaps','1'));await p.goto(U);await p.waitForTimeout(800);
 await p.evaluate(async()=>{const k=await (await fetch('packs/WH.json')).json();k.v='old';k.meta.map={file:'wuhan.jpg',note:k.meta.map.note};await LX.IDB.put(k)});
 await p.reload();await p.waitForTimeout(1200);await p.click('#t-maps');await city(p,'WH');
 await p.waitForFunction(()=>/\/wuhan\.webp/.test(document.getElementById('oimg').src),null,{timeout:10000}).catch(()=>{});
 const s6=await st(p);ok(s6.src==='wuhan.webp'&&s6.chip==='','city saved before the update shows its map: '+JSON.stringify(s6));
 errs.push(...p.errs);await c.close();
 // (a new phone, so the browser has never shown this map)
 [c,p]=await page(b,()=>localStorage.setItem('lin-nomaps','1'));await p.goto(U);await p.waitForTimeout(800);
 await p.evaluate(async()=>{await LX.IDB.put(await (await fetch('packs/WH.json')).json())});await p.reload();await p.waitForTimeout(1200);
 await c.setOffline(true);await p.click('#t-maps');await city(p,'WH');await p.waitForTimeout(1500);const s5=await st(p);
 ok(/Could not load/.test(s5.chip),'maps not saved, offline: message shown: '+JSON.stringify(s5));
 errs.push(...p.errs);await c.close();
 console.log('ERR',[...bad,...errs]);await b.close();process.exit(bad.length||errs.length?1:0)})();
