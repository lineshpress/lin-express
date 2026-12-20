// Tests download feedback (button + progress bar) and that finishing a download returns straight to Help > Downloads
// without showing the Route tab. Needs the site served from the repository root: python3 -m http.server 8765
const {chromium,devices}=require('playwright');const U=process.env.U||'http://localhost:8765/',D=process.argv[2]||'.';
const ok=(c,m)=>{console.log((c?'✓ ':'✗ ')+m);if(!c)bad.push(m)},bad=[];
(async()=>{const b=await chromium.launch();const c=await b.newContext({...devices['iPhone 13'],deviceScaleFactor:1,serviceWorkers:'block'});const p=await c.newPage();const errs=[];p.on('pageerror',e=>errs.push(e.message));
 await c.addInitScript(()=>{window.__flash=0;const tick=()=>{const r=document.getElementById('route'),bd=document.body;
   if(r&&bd&&!r.hidden&&getComputedStyle(bd).visibility!=='hidden'&&sessionStorage.getItem('lin-watch'))window.__flash++;
   const bz=document.querySelector('.busy'),m=bz&&/Downloading… (\d+)%/.exec(bz.textContent);if(m&&+m[1]>+(sessionStorage.getItem('lin-maxp')||0))sessionStorage.setItem('lin-maxp',m[1]);requestAnimationFrame(tick)};requestAnimationFrame(tick)});
 await p.goto(U);await p.waitForTimeout(800);
 await Promise.all([p.waitForNavigation().catch(()=>{}),p.click('#sugo')]);await p.waitForTimeout(1500);
 await p.click('#t-help');await p.click('[data-h=dl]');await p.waitForTimeout(300);
 await p.fill('#dlq','Shaanxi');await p.waitForTimeout(300);
 const cdp=await c.newCDPSession(p);await cdp.send('Network.emulateNetworkConditions',{offline:false,latency:200,downloadThroughput:40*1024,uploadThroughput:40*1024});
 await p.evaluate(()=>sessionStorage.setItem('lin-watch','1'));
 const btn=p.locator('[data-dl=XA]');await btn.scrollIntoViewIfNeeded();await btn.click();
 await p.waitForTimeout(4000);const t1=await btn.innerText(),bar1=await p.locator('#dlbar').innerText().catch(()=>'');
 await p.screenshot({path:D+'/dl_progress.png'});
 ok(/Downloading… \d+%/.test(t1),'button shows progress: '+t1);ok(/Downloading Xi.an/.test(bar1),'bar shows: '+bar1.replace(/\n/g,' '));
 await p.waitForTimeout(600);const t2=await btn.innerText().catch(()=>'(reloaded)');console.log('  later:',t2);
 await p.waitForEvent('load',{timeout:60000});await cdp.send('Network.emulateNetworkConditions',{offline:false,latency:0,downloadThroughput:-1,uploadThroughput:-1}).catch(()=>{});
 await p.waitForTimeout(1500);
 const st=await p.evaluate(()=>({flash:window.__flash,help:!document.getElementById('help').hidden,dl:!document.getElementById('h-dl').hidden,open:!!document.querySelector('.dlpv[data-g="SN"][open]'),have:Object.keys(LX.HAVE),resume:document.documentElement.dataset.resume||''}));
 await p.screenshot({path:D+'/dl_after.png'});
 const maxp=+(await p.evaluate(()=>sessionStorage.getItem('lin-maxp')||0));ok(maxp>=85,'progress climbs to the end before finishing (highest shown: '+maxp+'%)');
 ok(st.flash===0,'Route tab never shown after reload (frames: '+st.flash+')');ok(st.help&&st.dl,'back on Help > Downloads');ok(st.open,'Shaanxi opened');ok(st.have.includes('XA'),'Xi’an downloaded');ok(!st.resume,'page revealed');
 // failed download restores the button
 await c.setOffline(true);const b2=p.locator('[data-dl=SN], [data-dl^="SN"]');
 await p.fill('#dlq','Gansu');await p.waitForTimeout(300);const g=p.locator('.dlpv[data-g=GS] [data-dl]').first();await g.scrollIntoViewIfNeeded();const lab=await g.innerText();await g.click();await p.waitForTimeout(800);
 ok((await g.innerText())===lab&&!(await g.isDisabled()),'offline: button restored ('+lab+')');ok(/offline/.test(await p.locator('#dlbar').innerText()),'offline message in bar');
 console.log('ERR',errs);await b.close();process.exit(bad.length||errs.length?1:0)})();
