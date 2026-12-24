// Region packs, end to end: search a city that isn't downloaded, download it, plan, remove it, first-run setup, offline.
// Needs the site served from the repository root:  python3 -m http.server 8765   then   node source/tools/packs.js [shots-folder]
const {chromium,devices}=require('playwright');
const U=process.env.U||'http://localhost:8765/',D=process.argv[2]||'.';
(async()=>{const b=await chromium.launch();const errs=[];const ok=(c,m)=>{console.log((c?'✓ ':'✗ ')+m);if(!c)errs.push(m)};
 let c=await b.newContext({...devices['iPhone 13'],deviceScaleFactor:1});let p=await c.newPage();
 p.on('pageerror',e=>errs.push(e.message));
 await p.addInitScript(()=>{if(!localStorage.getItem('lin-setup')){localStorage.setItem('lin-setup','1');localStorage.setItem('lin-news','off');localStorage.setItem('lin-intro','none')}});
 await p.goto(U);await p.waitForTimeout(800);
 ok((await p.evaluate(()=>Object.keys(LX.HAVE).length))===0,'nothing downloaded at first');
 await p.fill('#to','Jianghan Road');await p.waitForTimeout(300);
 ok((await p.locator('.sug .pk').first().innerText()).includes('not downloaded'),'search offers Wuhan download');
 await p.keyboard.press('Enter');await p.waitForTimeout(300);await p.screenshot({path:D+'/pk_sheet.png'});
 await Promise.all([p.waitForNavigation(),p.click('[data-get]')]);await p.waitForTimeout(1200);
 ok(JSON.stringify(await p.evaluate(()=>Object.keys(LX.HAVE).sort()))==='["CNR","WH"]','Wuhan + trains downloaded');
 ok((await p.inputValue('#to')).includes('江汉路'),'destination filled in after download');
 ok((await p.locator('#res .times').textContent()).includes('Wuhan metro')&&await p.locator('#res ol.steps .card').count()>1,'route to Wuhan planned');
 const wm=await p.evaluate(()=>{const h=LX.HAVE.WH;return [h.mapBlob&&h.mapBlob.type,h.preBlob&&h.preBlob.type,h.preBlob&&h.preBlob.size,h.mapBlob&&h.mapBlob.size]});
 ok(wm[0]==='image/webp'&&wm[1]==='image/webp'&&wm[2]>1000&&wm[3]>wm[2],'Wuhan map saved as WebP with a preview '+JSON.stringify(wm));
 const om=await p.evaluate(()=>{const m=LX.OM.find(m=>m[0]==='WH');return m&&[m[4]&&m[4].slice(0,5),m[5],m[6]]});
 ok(om&&om[0]==='blob:'&&om[1]>500&&om[2]>500,'Wuhan map entry has the saved preview and size '+JSON.stringify(om));
 // a phone that saved Wuhan with the old JPEG map gets the WebP map and preview on its own
 await p.evaluate(async()=>{const h=LX.HAVE.WH,o={...h,v:'old',mapBlob:new Blob([new Uint8Array(10)],{type:'image/jpeg'})};delete o.preBlob;await LX.IDB.put(o)});
 await p.reload();await p.waitForTimeout(5500);
 const mg=await p.evaluate(async()=>{const o=(await LX.IDB.all()).find(x=>x.id==='WH');return [o.v===LX.PKX.cities.WH.v,o.mapBlob.type,!!o.preBlob]});
 ok(mg[0]&&mg[1]==='image/webp'&&mg[2],'old JPEG map replaced by WebP + preview '+JSON.stringify(mg));
 // a city whose preview is missing (same version) fetches only the preview, not the whole city again
 await p.evaluate(async()=>{const o=(await LX.IDB.all()).find(x=>x.id==='WH');delete o.preBlob;await LX.IDB.put(o)});
 const reqs=[];const onReq=r=>{const u=r.url().split('?')[0];if(/\/packs\/(WH\.json|maps\/wuhan(-pre)?\.webp)$/.test(u))reqs.push(u.split('/').pop())};p.on('request',onReq);
 await p.reload();await p.waitForTimeout(5500);p.off('request',onReq);
 const mp=await p.evaluate(async()=>{const o=(await LX.IDB.all()).find(x=>x.id==='WH');return [!!o.preBlob,o.preBlob&&o.preBlob.type,!!o.mapBlob]});
 ok(mp[0]&&mp[1]==='image/webp'&&mp[2]&&JSON.stringify(reqs)==='["wuhan-pre.webp"]','missing preview fetched on its own '+JSON.stringify([mp,reqs]));
 await p.click('#t-help');await p.click('[data-h=dl]');await p.waitForTimeout(200);await p.screenshot({path:D+'/pk_dl.png'});
 await Promise.all([p.waitForNavigation(),p.click('[data-rm=CNR]')]);await p.waitForTimeout(1000);
 await p.click('#t-route');await p.waitForTimeout(200);
 ok((await p.locator('#res').innerText()).includes('trains between regions'),'no-route message offers the train download');
 await c.close();
 c=await b.newContext({...devices['iPhone 13'],deviceScaleFactor:1});p=await c.newPage();p.on('pageerror',e=>errs.push(e.message));
 await p.goto(U);await p.waitForTimeout(800);await p.check('[data-pv=HB]');
 ok(await p.isChecked('[data-c=CNR]'),'setup: trains ticked with a region');
 await Promise.all([p.waitForNavigation(),p.click('#sugo')]);await p.waitForTimeout(1500);
 ok((await p.evaluate(()=>Object.keys(LX.HAVE).length))===3,'setup downloads the chosen region');
 await c.setOffline(true);await p.reload();await p.waitForTimeout(1200);
 ok((await p.evaluate(()=>Object.keys(LX.LN).filter(k=>k.startsWith('WH')).length))===18,'Wuhan works offline');
 console.log('ERR',errs);await b.close();process.exit(errs.length?1:0)})();
