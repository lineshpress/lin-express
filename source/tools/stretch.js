// The last stretch card at "You have arrived": Amap / Apple Maps by name, where I'm staying, a DiDi pickup line.
// Needs the site served from the repository root: python3 -m http.server 8765   then   node source/tools/stretch.js [shots-folder]
const {chromium,devices}=require('playwright');const U=process.env.U||'http://localhost:8765/',D=process.argv[2]||'.';
const bad=[],ok=(c,m)=>{console.log((c?'✓ ':'✗ ')+m);if(!c)bad.push(m)};
async function plan(p,a,z){for(const [f,v] of [['#from',a],['#to',z]]){await p.fill(f,v);await p.waitForTimeout(300);await p.keyboard.press('Enter');await p.waitForTimeout(300)}await p.waitForTimeout(400)}
(async()=>{const b=await chromium.launch();const c=await b.newContext({...devices['iPhone 13'],deviceScaleFactor:1,serviceWorkers:'block'});
 await c.addInitScript(()=>{localStorage.setItem('lin-setup','1');localStorage.setItem('lin-news','off');localStorage.setItem('lin-intro','none');
  Object.defineProperty(navigator,'clipboard',{value:{writeText:async t=>{window.__copied=t}}});Object.defineProperty(navigator,'share',{value:undefined})});
 await c.route('**/notices.json',r=>r.fulfill({json:{updated:'2026-12-21',notices:[]}}));
 const p=await c.newPage();const errs=[];p.on('pageerror',e=>errs.push(e.message));
 await p.goto(U);await p.waitForTimeout(800);
 // pickup lines
 const pk=await p.evaluate(()=>{const tram=Object.values(LX.ST).find(s=>s.city==='GZ'&&s.lines.length&&s.lines.every(l=>LX.LN[l]&&LX.LN[l].kind==='tram'));
  return {a:LX.pickupLine('GZ:公园前','D'),b:LX.pickupLine('GZ:公园前',null),c:LX.pickupLine('GZ:广州东站','A'),d:LX.pickupLine('GZ:广州南站',null),
   e:LX.pickupLine('R:广州南','B'),f:LX.pickupLine('T:港澳碼頭','A'),g:LX.pickupLine('GZ:公园前','B1/B2'),t:tram&&LX.pickupLine(tram.id,'A'),tz:tram&&tram.zh}});
 ok(pk.a==='地铁公园前站D口','metro with exit: '+pk.a);ok(pk.b==='地铁公园前站','metro, no exit: '+pk.b);
 ok(pk.c==='地铁广州东站A口','name ending 站 not doubled: '+pk.c);ok(pk.d==='地铁广州南站','metro station at the railway station: '+pk.d);
 ok(pk.e==='广州南站','railway station: name alone: '+pk.e);ok(pk.f==='港澳碼頭','ferry pier: name alone: '+pk.f);ok(pk.g==='地铁公园前站B1口','combined exit uses the first: '+pk.g);
 ok(pk.t&&!/地铁/.test(pk.t)&&pk.t.startsWith(pk.tz),'tram stop: name alone: '+pk.t);
 // links
 const u=await p.evaluate(()=>[LX.amapURL('汉庭&酒店#1','西安'),LX.appleURL('大雁塔',[34.2,108.9]),LX.appleURL('x',null)]);
 ok(u[0]==='https://uri.amap.com/search?keyword=%E6%B1%89%E5%BA%AD%26%E9%85%92%E5%BA%97%231&city=%E8%A5%BF%E5%AE%89&callnative=1&src=linexpress','Amap link: '+u[0]);
 ok(u[1]==='https://maps.apple.com/?daddr=%E5%A4%A7%E9%9B%81%E5%A1%94&dirflg=w&sll=34.2,108.9','Apple Maps link: '+u[1]);ok(u[2]==='https://maps.apple.com/?daddr=x&dirflg=w','Apple link without a hint');
 // a trip to a place
 await plan(p,'体育西路','Shamian Island');const pz=await p.evaluate(()=>LX.PLACES.find(x=>x.en==='Shamian Island').zh);
 const sx=p.locator('#res .stretch');const t=await sx.innerText().catch(()=>'');await p.screenshot({path:D+'/stretch_route.png',fullPage:true});
 ok(/Last stretch 最后一段/.test(t)&&/Walk to Shamian Island/.test(t),'card with the walk to the place: '+t.split('\n').slice(0,2).join(' | '));
 const am=await sx.locator('a[href*="uri.amap.com"]').first().getAttribute('href');
 ok(am.includes('keyword='+encodeURIComponent(pz)+'&')&&/city=%E5%B9%BF%E5%B7%9E&/.test(am),'Amap by Chinese name and city: '+am);
 ok(/地铁黄沙站/.test(t)&&/Get a ride 打车/.test(t),'pickup line for DiDi');
 ok(/Save where you.re staying/.test(t)&&/Needs mobile data\. Your trip plan works without it\./.test(t),'save link and data note');
 const dd=await sx.locator('a',{hasText:'Open DiDi'}).getAttribute('href');ok(/^diditaxi:\/\//.test(dd||''),'DiDi link: '+dd);
 ok(/If DiDi doesn.t open, open it yourself and paste the pickup\./.test(t),'DiDi fallback line');
 // share text unchanged
 await p.click('#res [data-share]');await p.waitForTimeout(300);const sh=await p.evaluate(()=>window.__copied||'');
 ok(/Arrive at /.test(sh)&&!/Last stretch|DiDi/.test(sh),'share text unchanged');
 // copy
 await sx.locator('[data-copy]').click();await p.waitForTimeout(200);const cp=await p.evaluate(()=>window.__copied);
 ok(/^地铁黄沙站/.test(cp||''),'Copy puts the pickup on the clipboard: '+cp);ok(await p.locator('.toast').count()>0,'Copied toast');
 // somewhere else
 await sx.locator('.sx-else input').fill('天河城');await p.waitForTimeout(100);
 const el=await sx.locator('.sx-else a').evaluateAll(a=>a.map(x=>x.href));
 ok(el.length===2&&el[0].includes(encodeURIComponent('天河城'))&&el[1].includes(encodeURIComponent('天河城')),'Somewhere else updates both links');
 await p.evaluate(()=>{window.__amap=0;document.querySelector('#res .sx-else a').addEventListener('click',e=>{window.__amap++;e.preventDefault()})});
 await sx.locator('.sx-else input').press('Enter');ok(await p.evaluate(()=>window.__amap)===1,'Return in "Somewhere else" opens Amap');
 // where I'm staying
 await sx.locator('[data-stay-edit]').click();await p.waitForTimeout(200);
 ok(await p.locator('#h-stay').isVisible(),'Save link opens Help → Where I’m staying');
 await p.fill('#stayin','Hotel "A" & <b>bold</b>');await p.click('#staysave');
 ok(await p.evaluate(()=>localStorage.getItem('lin-stay'))==='Hotel "A" & <b>bold</b>','saved on the phone');
 await p.click('#t-route');await p.waitForTimeout(200);await plan(p,'体育西路','公园前');
 const sx2=p.locator('#res .stretch');const t2=await sx2.innerText();
 ok(/Walk to where I.m staying: Hotel "A" & <b>bold<\/b>/.test(t2)&&await sx2.locator('b b').count()===0,'stay row shows the text escaped');
 const sh2=await sx2.locator('.sx-stay a').first().getAttribute('href');ok(sh2.includes(encodeURIComponent('Hotel "A" & <b>bold</b>')),'stay link encoded');
 ok(!/Walk to (?!where)/.test(t2)&&/地铁公园前站/.test(t2),'station-only trip: no place row, pickup at the station');
 await p.evaluate(()=>LX.staySet('   '));ok(await p.evaluate(()=>LX.stayGet()==='' && localStorage.getItem('lin-stay')===null),'spaces count as empty');
 await p.click('#t-help');await p.click('[data-h=stay]');await p.fill('#stayin','My flat');await p.press('#stayin','Enter');
 ok(await p.evaluate(()=>localStorage.getItem('lin-stay'))==='My flat','Return in the box saves');await p.click('#stayclear');
 ok(await p.evaluate(()=>localStorage.getItem('lin-stay'))===null&&await p.inputValue('#stayin')==='','Clear removes it');
 // step-by-step view: the last card
 await p.click('#t-route');await p.click('#gear');await p.click('#easybtn');await p.click('#sheet [data-done]');await p.waitForTimeout(300);
 for(let i=0;i<12&&await p.locator('#en:not([disabled])').count();i++){await p.click('#en');await p.waitForTimeout(100)}
 ok(await p.locator('#res .ecard .stretch').count()===1,'step-by-step: last card has the last stretch');await p.screenshot({path:D+'/stretch_easy.png',fullPage:true});
 await b.close();console.log(bad.length?'FAILED: '+bad.length:'all passed');console.log('ERR',JSON.stringify(errs));process.exit(bad.length||errs.length?1:0)})();
