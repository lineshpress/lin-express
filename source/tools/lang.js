// The app in Chinese: the switch (l1), a whole trip (l2), every screen with no English left (l3), odd cases (l4).
// Needs the site served from the repository root: python3 -m http.server 8765   then
//   node source/tools/lang.js [shots-folder] [part ...]
const {chromium,devices}=require('playwright');
const D=process.argv[2]||'/tmp',U='http://localhost:8765/index.html',only=process.argv.slice(3),errs=[],PH=devices['iPhone 13'];let B;const P={};
async function open(t,{ls={},opt={},hash='',setup=false}={}){
  const c=await B.newContext({...PH,viewport:{width:390,height:740},deviceScaleFactor:1,colorScheme:'light',serviceWorkers:'block',locale:'en-US',...opt});
  await c.addInitScript(o=>{if(!sessionStorage.getItem('t')){sessionStorage.setItem('t','1');for(const k in o)localStorage.setItem(k,o[k])}},{...(setup?{}:{'lin-setup':'1','lin-news':'off'}),'lin-intro':'none',...ls});
  const p=await c.newPage();p.setDefaultTimeout(8000);p.on('pageerror',e=>errs.push(t+': page error '+e.message));
  p.ok=(v,m)=>{console.log((v?'ok   ':'FAIL ')+t+' '+m);if(!v)errs.push(t+' '+m)};
  p.trip=async(a,z)=>{await p.evaluate(([a,z])=>{LX.pick('from',a,true);LX.pick('to',z,true)},[a,z]);await p.waitForTimeout(120)};
  p.shot=n=>p.screenshot({path:`${D}/lang_${t}_${n}.png`});p.ready=()=>p.waitForFunction(()=>window.LX&&document.documentElement.dataset.tr);
  p.has=async(sel,re,m)=>{const x=await p.locator(sel).first().innerText().catch(()=>'(missing)');p.ok(re.test(x),m+(re.test(x)?'':` — got "${x.slice(0,120)}"`))};
  await p.goto(U+hash);await p.ready();return p}

P.l1=async t=>{
  let p=await open(t,{opt:{locale:'zh-CN'}});
  await p.has('#t-route',/^Route$/,'someone who already uses the app stays in English, whatever the phone speaks');
  await p.click('#gear');p.ok((await p.locator('[data-lang-set]').allInnerTexts()).join('|')==='English|简体中文','the gear offers English and Chinese, not Khmer');
  p.ok(await p.locator('#sheet .op3').first().locator('[data-lang-set]').count()===2,'language is the first setting');
  p.ok(await p.locator('#sheet [data-lang-set=en]').getAttribute('aria-pressed')==='true','English is marked');
  await p.click('#sheet [data-done]');await p.click('#t-help');await p.click('#gear');
  await Promise.all([p.waitForEvent('load'),p.click('#sheet [data-lang-set=zh]')]);await p.ready();
  await p.has('#t-route',/^路线$/,'the bar is Chinese after choosing it');await p.has('#hmenu h2',/^帮助$/,'still on the same tab');
  p.ok(await p.evaluate(()=>document.documentElement.lang)==='zh-Hans','the page says it is Chinese');
  p.ok(await p.getAttribute('#from','placeholder')==='车站或地点','the hint in the search field is Chinese');
  p.ok(await p.getAttribute('#gear','aria-label')==='设置','labels for screen readers are Chinese');
  await p.reload();await p.ready();await p.has('#t-route',/^路线$/,'the choice is remembered');
  await p.click('#gear');await p.has('#sheeth',/^设置$/,'settings are Chinese');await p.shot('settings');
  await Promise.all([p.waitForEvent('load'),p.click('#sheet [data-lang-set=en]')]);await p.ready();await p.has('#t-route',/^Route$/,'and back to English');await p.context().close();
  p=await open(t,{setup:true,opt:{locale:'zh-CN'}});await p.has('#suh',/欢迎/,'a new Chinese phone starts in Chinese');
  p.ok(await p.locator('.su section').first().locator('[data-lang-set]').count()===2,'language is the first question');await p.shot('setup');
  await p.click('.su [data-set=corners][data-v=round]');
  await Promise.all([p.waitForEvent('load'),p.click('.su [data-lang-set=en]')]);await p.ready();
  await p.has('#suh',/Welcome/,'changing it during set-up keeps set-up open, in the new language');
  p.ok(await p.evaluate(()=>LX.getSet('corners'))==='round','and keeps what was already chosen');
  await Promise.all([p.waitForEvent('load'),p.click('.su [data-lang-set=zh]')]);await p.ready();
  await p.click('#sugo');await p.waitForTimeout(100);await p.reload();await p.ready();await p.has('#t-route',/^路线$/,'still Chinese after set-up');await p.context().close();
  p=await open(t,{setup:true,opt:{locale:'fr-FR'}});await p.has('#suh',/Welcome/,'any other phone starts in English');await p.context().close();
};
// every city and the trains between regions, straight into the app's storage
const packs=async p=>{await p.evaluate(async()=>{for(const id of [...Object.keys(LX.PKX.cities),...Object.keys(LX.PKX.rail)])await LX.IDB.put(await (await fetch('packs/'+id+'.json')).json())});await p.reload();await p.ready()};
// English still on the screen: not a name, not a word that is the same in Chinese
const left=p=>p.evaluate(()=>{const N=window._N=window._N||new Set([...Object.values(LX.ST).map(s=>s.en),...LX.PLACES.map(x=>x.en||x[0]),...Object.values(LX.D.cities||{}).map(c=>c[0]),'Guangzhou','Foshan','Shenzhen','Dongguan','Hong Kong','Macau',...Object.values(LX.PKX.cities).map(c=>c.en),...Object.values(LX.PKX.provinces).map(c=>c[0])].flatMap(x=>[String(x).trim(),String(x).trim().replace(/\.$/,'')]));
  const W=/^(Lin Express|English|Language|Wi-Fi|iPhone|Beta \d+(\.\d+)+|iPad|Safari|Chrome|DeepSeek|Kimi|ChatGPT|Gemini|Claude|VPN|AI|MB|KB|Visa|Mastercard|Apple|Google|Rail Map Painter|railmapgen\/rmp-gallery|railmapgen|rmp-gallery|GPL-3\.0|OpenStreetMap|Wikidata|ODbL|CC0|CC BY-SA 4\.0|Alan Fan Pei|Fei0316|Raymond Lim|Inner circle|Outer circle|APM|IFS|T\.O\.P( .*)?|This Is Our Place|Mall|M-TR|MOP \d+|[0-9a-f]{4,10}|LED|A|G|D|C|railway station|Portas do Cerco|Metro|Tide Park|App|SRT|Macao|BRT|MTR|LRT|[A-Z]{1,3}\d{0,3}[A-Z]?|(T\d)+|[\w-]+\.(com|org|cn))$/;
  const out=new Set(),w=document.createTreeWalker(document.body,4);let n;while(n=w.nextNode()){const e=n.parentElement;if(!e||/SCRIPT|STYLE/.test(e.nodeName)||e.closest('#intro,svg#map,[hidden]')||!e.getClientRects().length)continue;
    const t=n.data.replace(/（[0-9a-f]{10}）/,'').replace(/\s+/g,' ').trim();if(!/[A-Za-z]{2}/.test(t)||N.has(t)||e.closest('.ext'))continue;   // .ext: what is at an exit, partly known in English only
    for(const m of t.split(' · ').flatMap(y=>N.has(y.replace(/^(⇄|往) /,''))?[]:y.match(/\p{Script=Latin}[\p{Script=Latin}\d_’'.,&\/() :+–-]*/gu)||[])){const x=m.replace(/[ ,.(:+-]+$/,'').trim();if(x.length<2||N.has(t.replace(/^(⇄|往) /,''))||W.test(x)||N.has(x)||N.has(x+')')||x.split(/ railway station| - |, /).every(y=>!y||N.has(y)||W.test(y)))continue;out.add(x+' ← '+t.slice(0,70))}}
  for(const e of document.querySelectorAll('[aria-label],[placeholder],[title]'))for(const a of ['aria-label','placeholder','title']){const v=e.getAttribute(a);if(v&&/[A-Za-z]{3}/.test(v)&&!/[\u4e00-\u9fff]/.test(v)&&!N.has(v)&&!W.test(v)&&!e.closest('svg#map,#intro'))out.add(a+': '+v)}
  return [...out]});
const clean=async(p,m)=>{const x=await left(p);p.ok(!x.length,`${m}: no English left${x.length?` (${x.length}) `+JSON.stringify(x.slice(0,12)):''}`)};
const wide=async(p,m)=>p.ok(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),m+': nothing wider than the screen');
const zh={'lin-lang':'zh'};

P.l2=async t=>{                                                    // a whole trip
  const p=await open(t,{ls:{...zh,'gzsz-metro':JSON.stringify({recent:[['GZ:体育西路','SZ:机场']]})},opt:{permissions:['clipboard-read','clipboard-write']}});
  await clean(p,'start');await p.has('.recent',/体育西路 → 机场/,'recent trips use the Chinese names');
  await p.trip('GZ:公园前','GZ:广州塔');await p.has('#res',/约¥\d/,'the fare is still worked out');
  await p.trip('GZ:公园前','SZ:福田');await p.waitForTimeout(200);await clean(p,'Guangzhou to Shenzhen');await wide(p,'trip');
  await p.has('#res',/Gongyuanqian/,'station names keep the English');await p.has('#res',/公园前/,'and the Chinese');await p.shot('trip');
  for(const [a,z] of [['GZ:体育西路','HK:旺角'],['SZ:机场','MO:媽閣'],['GZ:公园前','GZ:杨箕'],['GZ:祖庙','DG:东莞火车站']]){await p.trip(a,z);await p.evaluate(()=>document.querySelectorAll('details').forEach(d=>d.open=true));await clean(p,a+' to '+z);await wide(p,a+' to '+z)}
  await p.trip('GZ:体育西路','HK:旺角');
  await p.click('[data-staffdest]');p.ok(!/Excuse me|Thank you|Show this/.test(await p.innerText('#ovl')),'the card for staff has no English lines');await p.shot('staff');await p.click('#ox');
  const say=await p.evaluate(()=>{const o=[];const S=window.SpeechSynthesisUtterance;window._say=o;window.speechSynthesis.speak=u=>o.push([u.lang,u.text]);return !!S});
  await p.click('[data-guide]');let steps=0;for(let i=0;i<80&&await p.locator('#gn').count();i++){const x=await left(p);if(x.length){p.ok(false,'guide step '+i+' '+JSON.stringify(x.slice(0,5)));break}
    if(await p.locator('#ovl [data-say]').count())for(const b of await p.locator('#ovl [data-say]').all())await b.evaluate(e=>e.click());await p.click('#gn');steps++}
  p.ok(steps>6,`the guide runs to the end in Chinese (${steps} presses)`);
  const sp=await p.evaluate(()=>window._say);p.ok(sp.length&&sp.every(x=>x[0]==='zh-CN'&&!/[A-Za-z]{3}/.test(x[1])),`read aloud speaks Chinese (${sp.length}) `+JSON.stringify(sp.find(x=>/[A-Za-z]{3}/.test(x[1]))||sp[0]||''));
  await p.evaluate(()=>{window._sh='';navigator.share=o=>{window._sh=o.text;return Promise.resolve()};Object.defineProperty(navigator,'share',{value:o=>{window._sh=o.text;return Promise.resolve()}})});
  await p.click('[data-share]');await p.waitForTimeout(100);const sh=await p.evaluate(()=>window._sh||navigator.clipboard.readText());
  p.ok(/乘坐/.test(sh)&&!/\b(Take|Change|Arrive|Ride|About)\b/.test(sh),'shared text is Chinese: '+sh.split('\n').slice(0,5).join(' / '));
  const miss=await p.evaluate(()=>[...LG.miss]);p.ok(!miss.length,'nothing asked for that has no Chinese '+JSON.stringify(miss.slice(0,8)));await p.context().close();
};
P.l3=async t=>{                                                    // every screen, with every city downloaded
  const p=await open(t,{ls:zh});await packs(p);
  await p.click('#t-help');for(const k of await p.$$eval('[data-h]',x=>x.map(e=>e.dataset.h))){await p.click(`[data-h="${k}"]`);await p.evaluate(()=>document.querySelectorAll('#help details').forEach(d=>d.open=true));await p.waitForTimeout(30);await clean(p,'help '+k);await wide(p,'help '+k);await p.click('#t-help')}
  await p.click('#t-lines');
  const cities=async(h,m)=>{await p.click(h+' .cbtn');const x=await left(p);if(x.length)p.ok(false,m+' list '+JSON.stringify(x.slice(0,6)));const l=await p.evaluate(()=>[...new Set([...document.querySelectorAll('#cpop [data-cgo]')].map(b=>b.dataset.cgo))]);await p.keyboard.press('Escape');
    for(const c of l){await p.evaluate(([h,c])=>{document.querySelector(h+' .cbtn').click();document.querySelector(`#cpop [data-cgo="${c}"]`).click();document.querySelectorAll('#lines details').forEach(d=>d.open=true)},[h,c]);const x=await left(p);if(x.length)p.ok(false,m+' '+c+' '+JSON.stringify(x.slice(0,6)))}return l.length};
  const n=await cities('.citysel2','lines');p.ok(n>40,'looked at the lines of '+n+' cities');
  await p.click('#t-maps');const m=await cities('#omsel','maps');p.ok(m>30,'looked at '+m+' maps');await p.shot('maps');
  await p.click('#t-rail');await p.evaluate(()=>document.querySelectorAll('#rail details').forEach(d=>d.open=true));await p.waitForTimeout(400);await clean(p,'trains');await wide(p,'trains');await p.shot('rail');
  const miss=await p.evaluate(()=>[...LG.miss]);p.ok(!miss.length,'nothing asked for that has no Chinese '+JSON.stringify(miss.slice(0,8)));await p.context().close();
};
P.l5=async t=>{                                                    // a trip in every city
  const p=await open(t,{ls:zh});await packs(p);
  await p.click('#t-route');const ids=await p.evaluate(()=>{const o=[];for(const c of Object.keys(LX.PKX.cities)){const s=Object.values(LX.ST).filter(s=>s.city===c&&s.kind!=='rail');if(s.length)o.push([c,s[0].id,s[s.length-1].id])}return o});
  for(const [c,a,z] of ids){await p.trip(a,z);const x=await left(p);if(x.length)p.ok(false,'trip in '+c+' '+JSON.stringify(x.slice(0,6)))}p.ok(ids.length>40,'a trip in each of '+ids.length+' cities');
  await p.trip('GZ:公园前','BJ:西直门');await clean(p,'Guangzhou to Beijing');await p.shot('beijing');
  const miss=await p.evaluate(()=>[...LG.miss]);p.ok(!miss.length,'nothing asked for that has no Chinese '+JSON.stringify(miss.slice(0,8)));await p.context().close();
};
P.l4=async t=>{                                                    // odd cases
  let p=await open(t,{ls:{'lin-lang':'km'}});await p.has('#t-route',/^Route$/,'a language that is not offered gives English');await p.context().close();
  p=await open(t,{ls:{'lin-lang':'zz<b>'}});await p.has('#t-route',/^Route$/,'junk gives English');await p.context().close();
  // storage blocked: no reload loop, a message instead
  const c=await B.newContext({...PH,serviceWorkers:'block'});await c.addInitScript(()=>{Storage.prototype.setItem=function(){throw new Error('blocked')}});p=await c.newPage();let loads=0;p.on('load',()=>loads++);p.on('pageerror',e=>errs.push(t+': page error '+e.message));await p.goto(U);await p.waitForFunction(()=>window.LX,null,{timeout:30000});
  await p.evaluate(()=>document.querySelector('[data-lang-set=zh]').click());await p.waitForTimeout(500);if(loads!==1)errs.push('storage blocked: reloaded '+loads);console.log((loads===1?'ok   ':'FAIL ')+t+' storage blocked: no reload loop');await c.close();
  // a city whose text has no Chinese yet: English, never blank
  p=await open(t,{ls:zh});await p.evaluate(async()=>{const k=await (await fetch('packs/WH.json')).json();k.lines[0].note='Brand new note.';k.meta.pay='Pay somehow.';await LX.IDB.put(k)});await p.reload();await p.ready();
  await p.click('#t-help');await p.evaluate(()=>document.querySelector('[data-h=pay]').click()).catch(()=>{});p.ok(/Pay somehow\./.test(await p.evaluate(()=>document.getElementById('pay').textContent)),'text without a translation shows in English');await p.context().close();
  // asleep on the train: offline, reloaded, still Chinese
  const o=await B.newContext({...PH,locale:'zh-CN'});p=await o.newPage();await p.goto(U);await p.waitForFunction(()=>window.LX,null,{timeout:30000});await p.evaluate(()=>{localStorage.setItem('lin-setup','1');localStorage.setItem('lin-news','off')});await p.evaluate(()=>navigator.serviceWorker.ready);await p.waitForTimeout(2500);await o.setOffline(true);await p.reload();await p.waitForFunction(()=>window.LX,null,{timeout:30000});
  const tx=await p.innerText('#t-route');if(tx!=='路线')errs.push('offline: '+tx);console.log((tx==='路线'?'ok   ':'FAIL ')+t+' offline and reloaded, still Chinese');await o.close();
  // dark, large text, small phone: nothing cut
  p=await open(t,{ls:{...zh,'lin-text':'l'},opt:{viewport:{width:320,height:600}}});await p.trip('GZ:公园前','SZ:福田');await wide(p,'320 wide, large text');await p.shot('small');await p.click('#gear');await p.shot('gear');await p.context().close();
};
P.l6=async t=>{                                                    // what a mainland reader types and hears
  const p=await open(t,{ls:zh});
  const top=q=>p.evaluate(q=>{const r=LX.search(q).filter(x=>x.id);return r.length?r[0].id:null},q);
  for(const [q,id] of [['铜锣湾','HK:銅鑼灣'],['中环','HK:中環'],['九龙塘','HK:九龍塘'],['关闸','MO:關閘'],['香港西九龙','R:香港西九龍'],['妈阁','MO:媽閣'],['銅鑼灣','HK:銅鑼灣'],['珠海站','R:珠海'],['韶关站','R:韶关'],['深圳北火车站','SZ:深圳北站']]){const g=await top(q);p.ok(g===id||(q.includes('深圳北')&&/深圳北/.test(g)),`typing ${q} finds ${id} (${g})`)}
  const say=(a,z)=>p.evaluate(([a,z])=>{LX.pick('from',a,true);LX.pick('to',z,true);window._sh='';Object.defineProperty(navigator,'share',{configurable:true,value:o=>{window._sh=o.text;return Promise.resolve()}});document.querySelector('[data-share]').click();return window._sh},[a,z]);
  const f=await say('SZ:海上世界','MO:媽閣');p.ok(f.length>60&&!/邮轮中心火车站|碼頭下车|站站|口岸口岸/.test(f)&&!/开车前30分钟/.test(f.split('\n').filter(x=>/碼頭|邮轮/.test(x)).join()),'a ferry trip does not talk about railway stations: '+f.replace(/\n/g,' / ').slice(0,420));
  const r=await say('GZ:公园前','SZ:福田');p.ok(!/站站/.test(r),'no 站站: '+r.replace(/\n/g,' / ').slice(0,420));p.ok(/\d小时/.test(r)&&!/小时0\d分/.test(r),'2小时4分钟, not 04');
  const x=await p.evaluate(()=>[['HK:上環','D'],['HK:銅鑼灣','A'],['GZ:珠江新城','C'],['GZ:杨箕','A']].map(([id,l])=>LX.exTxt(id,LX.EXITS[id].find(e=>e[0]===l))));
  p.ok(/港澳/.test(x[0])&&/信德中心/.test(x[0]),'an exit keeps its landmark: '+x[0]);p.ok(/時代廣場/.test(x[1]),x[1]);p.ok(!/花城大道/.test(x[2]),'and is not given another street: '+x[2]);p.ok(x[3]==='中山一路',x[3]);
  const en=await p.evaluate(()=>{const o=[];let n=0;for(const id in LX.EXITS)for(const e of LX.EXITS[id]){const s=LX.exTxt(id,e);if(!s)continue;n++;if(!/[\u4e00-\u9fff]/.test(s))o.push(id+' '+e[0]+' '+s)}return [n,o]});
  p.ok(en[0]>1500&&en[1].length<60,`exits only in English: ${en[1].length} of ${en[0]} ${en[1].slice(0,3).join(' | ')}`);
  await p.context().close();
};
(async()=>{B=await chromium.launch();await Promise.all(Object.keys(P).filter(k=>!only.length||only.includes(k)).map(k=>P[k](k).catch(e=>errs.push(k+': '+e.message.split('\n')[0]))));await B.close();console.log('ERR',JSON.stringify(errs));process.exit(errs.length?1:0)})();
