// The station sign look: settings, bar, form, answer, boards, map, guide, other tabs.
// Needs the site served from the repository root: python3 -m http.server 8765   then
//   node source/tools/sign.js [shots-folder] [part ...]     parts: t1 t2 ... (default: all, side by side)
const {chromium,devices}=require('playwright');const fs=require('fs'),path=require('path');
const D=process.argv[2]||'/tmp',U='http://localhost:8765/index.html',only=process.argv.slice(3);const errs=[];
const PH=devices['iPhone 13'];
const lum=([r,g,b])=>{const f=v=>{v/=255;return v<=.03928?v/12.92:((v+.055)/1.055)**2.4};return .2126*f(r)+.7152*f(g)+.0722*f(b)};
const ratio=(a,b)=>{const x=lum(a),y=lum(b);return (Math.max(x,y)+.05)/(Math.min(x,y)+.05)};
const P={};
let B;
// at most four pages start at the same time: starting is the heavy part, and a busy computer would run into the time limit
let busy=0;const queue=[],turn=async f=>{if(busy>=4)await new Promise(r=>queue.push(r));else busy++;try{return await f()}finally{const n=queue.shift();if(n)n();else busy--}};
// a page with the first-run setup done; ls = extra saved things, opt = context options
async function open(t,{ls={},opt={},go=true}={}){
  const c=await B.newContext({...PH,viewport:{width:390,height:740},deviceScaleFactor:1,colorScheme:'light',serviceWorkers:'block',...opt});
  await c.addInitScript(o=>{if(!sessionStorage.getItem('t')){sessionStorage.setItem('t','1');for(const k in o)localStorage.setItem(k,o[k])}},{'lin-setup':'1','lin-news':'off','lin-intro':'none',...ls});
  const p=await c.newPage();p.setDefaultTimeout(8000);p.on('pageerror',e=>errs.push(t+': page error '+e.message));
  p.ok=(v,m)=>{console.log((v?'ok   ':'FAIL ')+t+' '+m);if(!v)errs.push(t+' '+m)};
  p.trip=async(a,z)=>{await p.evaluate(([a,z])=>{LX.pick('from',a,true);LX.pick('to',z,true)},[a,z]);await p.waitForTimeout(120)};
  p.shot=n=>p.screenshot({path:`${D}/sign_${t}_${n}.png`});
  if(go)await turn(async()=>{await p.goto(U);await p.waitForFunction(()=>window.LX,null,{timeout:30000})});
  return p}

P.t1=async t=>{
  const favs=[{id:'SZ:福田',label:'Hotel'},{id:'GZ:公园前',label:'Work'}],recent=[['GZ:体育西路','SZ:机场'],['GZ:公园前','GZ:广州塔'],['SZ:福田','GZ:广州塔']];
  let p=await open(t,{ls:{'lin-look':'calm','lin-favs':JSON.stringify(favs),'gzsz-metro':JSON.stringify({from:'GZ:广州南站',to:'GZ:广州塔',mode:'few',recent})}});
  const s=await p.evaluate(()=>({f:JSON.parse(localStorage.getItem('lin-favs')),g:JSON.parse(localStorage.getItem('gzsz-metro')),look:localStorage.getItem('lin-look'),d:{...document.documentElement.dataset}}));
  p.ok(s.f.length===2&&s.f[0].label==='Hotel','update keeps saved places');
  p.ok(s.g.recent.length>=3&&s.g.recent.some(r=>r[1]==='SZ:机场')&&s.g.mode==='few','update keeps recents and Fewer changes');
  p.ok(s.look===null&&!s.d.look,'old look setting is gone');
  p.ok(s.d.text==='s'&&s.d.corners==='crisp'&&s.d.map==='behind'&&s.d.line==='side','defaults: small, square, behind, beside');
  await p.evaluate(()=>LX.setSet&&LX.setSet('corners','round'));await p.reload();await p.waitForFunction(()=>window.LX,null,{timeout:30000});
  p.ok(await p.evaluate(()=>LX.getSet&&LX.getSet('corners')==='round'&&document.documentElement.dataset.corners==='round'),'a setting is remembered');
  const html=fs.readFileSync(path.join(__dirname,'../../index.html'),'utf8');p.ok(/dataset\[k\]/.test(html.slice(0,html.indexOf('<style>'))),'settings are applied before the page is drawn');
  await p.context().close();
  p=await open(t,{ls:{'lin-text':'zzz','lin-map':'top'}});
  p.ok(await p.evaluate(()=>document.documentElement.dataset.text==='s'&&document.documentElement.dataset.map==='top'),'a broken value falls back, a good one is kept');
  for(const th of ['light','dark']){
    const r=await p.evaluate(th=>{document.documentElement.dataset.theme=th;const e=document.body.appendChild(document.createElement('i')),g=n=>{e.style.color='';e.style.color=`var(--${n})`;return getComputedStyle(e).color.match(/[\d.]+/g).slice(0,3).map(Number)};
      const o={};for(const n of ['ink','page','mute','card','soft','tinti','tint','signm','sign','signi','sign2','acci','acc','link','platei','plate','warn'])o[n]=g(n);e.remove();return o},th);
    for(const [a,b] of [['ink','page'],['ink','card'],['mute','card'],['mute','page'],['mute','soft'],['tinti','tint'],['signm','sign'],['signm','sign2'],['signi','sign'],['acci','acc'],['link','page'],['link','card'],['platei','plate'],['warn','card']]){const q=ratio(r[a],r[b]);p.ok(q>=4.5&&String(r[a])!==String(r[b]),`${th}: ${a} on ${b} is ${q.toFixed(1)}:1`)}}
  const css=fs.readFileSync(path.join(__dirname,'../looks.css'),'utf8').replace(/\/\*[\s\S]*?\*\//g,'').replace(/:root\{[^}]*\}/,'').replace(/@dark\{[^}]*\}/,'');
  const raw=css.match(/#[0-9a-f]{3,8}\b(?=[;,}\s)])/gi)||[];p.ok(!raw.length&&/@dark\{/.test(fs.readFileSync(path.join(__dirname,'../looks.css'),'utf8')),'no loose colours outside the two colour blocks '+raw.slice(0,5));
  await p.context().close()};

P.t2=async t=>{
  let p=await open(t);const top=()=>p.evaluate(()=>Math.round(scrollY)),tabs=['lines','maps','help','rail','route'];
  const seen=async()=>p.evaluate(()=>{const r=document.querySelector('nav').getBoundingClientRect();return r.top>innerHeight*.75&&r.bottom<=innerHeight&&r.width>300&&[...document.querySelectorAll('nav button')].every(b=>{const q=b.getBoundingClientRect(),e=document.elementFromPoint(q.x+q.width/2,q.y+q.height/2);return q.height>=44&&b.contains(e)})});
  let all=true;for(const n of tabs){await p.click('#t-'+n);await p.waitForTimeout(60);const v=await p.isVisible('#'+n);await p.evaluate(()=>scrollTo(0,9e6));await p.waitForTimeout(60);const b=await seen();const clear=await p.evaluate(n=>{const l=document.querySelector('footer').getBoundingClientRect(),b=document.querySelector('nav').getBoundingClientRect();return l.bottom<=b.top+30},n);if(!v||!b||!clear){all=false;console.log('   ',n,v,b,clear)}}
  p.ok(all,'every tab opens from the bar, which stays in view at the end of every page');
  await p.click('#t-lines');await p.evaluate(()=>scrollTo(0,700));await p.waitForTimeout(60);const y1=await top();await p.click('#t-route');await p.click('#t-lines');await p.waitForTimeout(80);
  p.ok(y1>300&&Math.abs(await top()-y1)<4,'a tab comes back to where it was scrolled: '+y1);
  await p.click('#t-lines');await p.waitForFunction(()=>scrollY===0,null,{timeout:2000}).catch(()=>{});p.ok(await top()===0,'tapping the open tab goes to the top');
  const open1=async()=>{await p.click('#gear');await p.waitForTimeout(60);return p.evaluate(()=>{const s=document.getElementById('sheet');return !!s&&s.getBoundingClientRect().height>200&&s.contains(document.activeElement)})},shut=()=>p.evaluate(()=>{const s=document.getElementById('sheet');return s.getBoundingClientRect().height===0&&document.activeElement.id==='gear'});
  p.ok(await open1(),'the gear opens the settings and focus moves in');await p.keyboard.press('Escape');p.ok(await shut(),'Escape closes it');
  await open1();await p.click('#sheet [data-done]');p.ok(await shut(),'Done closes it');await open1();await p.mouse.click(195,30);p.ok(await shut(),'tapping outside closes it');
  await open1();await p.shot('sheet');p.ok(await p.evaluate(()=>{const s=document.getElementById('sheet');return s.scrollHeight<=s.clientHeight+1&&s.scrollWidth<=s.clientWidth}),'the settings fit without scrolling at 390 by 740');
  for(let i=0;i<30;i++)await p.keyboard.press('Tab');p.ok(await p.evaluate(()=>document.getElementById('sheet').contains(document.activeElement)),'the keyboard stays inside while it is open');
  let bad=[];for(const [k,vs] of Object.entries({text:['m','l','s'],corners:['soft','round','crisp'],map:['top','end','behind'],line:['gap','side']}))for(const v of vs){await p.click(`#sheet [data-set=${k}][data-v=${v}]`);const g=await p.evaluate(([k,v])=>document.documentElement.dataset[k]===v&&localStorage.getItem('lin-'+k)===v&&[...document.querySelectorAll(`[data-set=${k}]`)].every(b=>(b.getAttribute('aria-pressed')==='true')===(b.dataset.v===v)),[k,v]);if(!g)bad.push(k+v)}
  p.ok(!bad.length,'every choice applies at once, is saved and shows as chosen '+bad);
  await p.click('#themesbtn');await p.click('#themes [data-th=dark]');p.ok(await p.evaluate(()=>getComputedStyle(document.body).backgroundColor==='rgb(12, 14, 17)'&&localStorage.getItem('lin-theme')==='dark'),'Dark applies');await p.shot('sheet_dark');await p.click('#themes [data-th=auto]');await p.click('#themes [data-back]');
  await p.click('#easybtn');p.ok(await p.evaluate(()=>document.body.classList.contains('easy')&&document.getElementById('easybtn').getAttribute('aria-pressed')==='true'&&localStorage.getItem('lin-easy')==='1'),'Easy view turns on');await p.click('#easybtn');await p.click('#sheet [data-done]');
  await p.evaluate(()=>{document.body.insertAdjacentHTML('beforeend','<div class="toast">Hello</div><div class="updbar" id="u9">New version</div><div class="updbar dlbar" id="d9">Downloading</div>')});
  p.ok(await p.evaluate(()=>{const n=document.querySelector('nav').getBoundingClientRect().top;return ['.toast','#u9','#d9'].every(q=>document.querySelector(q).getBoundingClientRect().bottom<=n)}),'messages sit above the bar');
  await p.context().close();
  p=await open(t,{opt:{viewport:{width:360,height:640}},ls:{'lin-text':'l'}});p.ok(await p.evaluate(()=>{const n=document.querySelector('nav');return [...n.querySelectorAll('button')].every(b=>b.scrollWidth<=b.clientWidth+1)&&document.documentElement.scrollWidth<=360}),'the bar labels fit at 360');await p.context().close()};

P.t3=async t=>{
  const favs=[{id:'WH:江汉路',label:'Home'},{id:'SZ:福田',label:'Hotel'},{id:'GZ:公园前',label:'Work'}],recent=[['GZ:体育西路','SZ:机场'],['GZ:公园前','HK:中環']];
  let p=await open(t,{ls:{'lin-favs':JSON.stringify(favs),'gzsz-metro':JSON.stringify({from:'GZ:广州南站',to:'GZ:广州塔',mode:'fast',recent})}});
  const S=()=>p.evaluate(()=>({to:document.getElementById('to').value,from:document.getElementById('from').value,steps:document.querySelectorAll('#res ol.steps>li').length,trip:document.getElementById('res').innerText.includes('Canton Tower'),sug:document.querySelectorAll('.sug').length,act:document.activeElement.id,rec:[...document.querySelectorAll('#recent button')].filter(b=>b.offsetParent).length}));
  const a=await S();p.ok(a.rec===2&&!a.sug,'recent trips show without opening anything: '+a.rec);p.ok(/^Canton Tower/.test(a.to),'the station name is in the field: '+a.to);
  await p.click('[data-clr=to]');await p.waitForTimeout(60);const b=await S();await p.shot('popup');
  p.ok(b.trip&&b.steps===a.steps&&b.steps>0,'tapping × keeps the trip on screen');p.ok(b.act==='to'&&b.sug===1&&b.to==='','it opens an empty search box and the popup');p.ok(b.rec===2,'recents still show while searching');
  const pop=await p.evaluate(()=>{const q=document.querySelector('.sug'),r=q.getBoundingClientRect(),R=document.getElementById('recent').getBoundingClientRect(),v=[...q.querySelectorAll('button')].filter(b=>b.offsetParent).map(b=>b.id||b.innerText.trim().split('\n')[0]);return {h:r.height,top:r.top-R.bottom,v}});
  p.ok(pop.h<=340&&pop.top>=-1&&pop.top<30,'a small popup, right under the recents: '+Math.round(pop.h)+'px');
  const o=['Hotel','Work'].map(l=>pop.v.findIndex(x=>x.startsWith(l))).concat(pop.v.indexOf('near'),pop.v.indexOf('fadd'));p.ok(o.every((x,i)=>x>=0&&(!i||x>o[i-1])),'saved places, then nearest station, then save a place: '+pop.v);
  await p.keyboard.press('Escape');await p.waitForTimeout(60);let c=await S();p.ok(c.to===a.to&&c.trip&&!c.sug,'Escape brings the station back');
  await p.click('#to');await p.waitForTimeout(40);p.ok((await S()).sug===1,'tapping the name opens it too');await p.click('.top h1');await p.waitForTimeout(60);c=await S();p.ok(c.to===a.to&&!c.sug,'tapping outside brings the station back');
  await p.click('[data-clr=to]');await p.keyboard.type('zzzzqq');await p.waitForTimeout(80);const none=await p.locator('.sug').innerText();p.ok(/isn't in Lin Express/.test(none)&&/Amap/.test(none)&&/AI/.test(none),'nonsense gets the Amap and AI help');
  await p.click('[data-clr=to]');await p.waitForTimeout(60);c=await S();p.ok(c.to===a.to&&c.trip&&!c.sug,'closing after nonsense brings the station back');
  await p.click('[data-clr=to]');await p.keyboard.type('zzzzqq');await p.click('#from');await p.waitForTimeout(60);c=await S();p.ok(c.to===a.to&&c.act==='from'&&c.sug===1,'moving to the other box restores the first one');await p.keyboard.press('Escape');
  await p.click('[data-clr=to]');await p.keyboard.type('Futian');await p.waitForTimeout(80);await p.locator('.sug button').first().click();await p.waitForTimeout(150);c=await S();p.ok(/Futian/.test(c.to)&&!c.sug&&/Futian/.test(await p.locator('#res').innerText()),'choosing a result plans it: '+c.to);
  await p.click('[data-clr=from]');await p.keyboard.type('Shamian');await p.waitForTimeout(80);p.ok(/Nearest station/.test(await p.locator('.sug').innerText()),'places still offered');
  await p.fill('#from','Jianghan Road');await p.waitForTimeout(80);p.ok(/not downloaded/.test(await p.locator('.sug .pk').first().innerText()),'cities not downloaded still offered');await p.keyboard.press('Escape');
  // recents: one tap, and nothing half-made is added to the list
  const r1=await p.evaluate(()=>{const b=[...document.querySelectorAll('#recent button')].find(b=>/Airport/.test(b.innerText));b.click();return b.innerText});await p.waitForTimeout(150);
  const rc=await p.evaluate(()=>({t:document.getElementById('to').value,f:document.getElementById('from').value,r:JSON.parse(localStorage.getItem('gzsz-metro')).recent}));
  p.ok(/Tiyu Xilu/.test(rc.f)&&/Airport/.test(rc.t),'one tap loads a recent trip: '+r1);p.ok(!rc.r.some(x=>x[0]==='GZ:体育西路'&&x[1]!=='SZ:机场'),'no half-changed trip is remembered');
  // saved places
  await p.click('[data-clr=to]');await p.locator('.sug button',{hasText:'Hotel'}).first().click();await p.waitForTimeout(100);p.ok(/福田/.test((await S()).to),'tapping Hotel uses Hotel: '+(await S()).to);
  await p.click('[data-clr=to]');await p.click('#fedit');await p.locator('#favpanel .row',{hasText:'Work'}).locator('[data-fdel]').click();
  p.ok(await p.evaluate(()=>{const f=JSON.parse(localStorage.getItem('lin-favs')).map(x=>x.label);return f.join()==='Home,Hotel'}),'removing Work removes Work, and keeps the place in a city not downloaded');await p.shot('favedit');await p.keyboard.press('Escape');
  await p.click('[data-clr=to]');await p.click('#fadd');await p.click('[data-l=Other]');await p.click('#fsv');p.ok(await p.evaluate(()=>JSON.parse(localStorage.getItem('lin-favs')).length===3),'saving a place works');await p.keyboard.press('Escape');
  // swap, when, preference
  const s0=await S();await p.click('#swap');await p.waitForTimeout(80);const s1=await S();p.ok(s1.from===s0.to&&s1.to===s0.from,'swap');
  await p.selectOption('#when','dep');await p.fill('#wt','09:30');await p.dispatchEvent('#wt','change');await p.waitForTimeout(80);p.ok(await p.isVisible('#wt')&&/09:30/.test(await p.locator('#res').innerText()),'Leave at shows the time box and changes the times');
  await p.selectOption('#when','arr');await p.waitForTimeout(80);p.ok(/Leave by/.test(await p.locator('#res').innerText()),'Arrive by works');await p.selectOption('#when','now');p.ok(!await p.isVisible('#wt'),'Leave now hides the time box');
  await p.click('#way');p.ok(/Fewer changes/.test(await p.locator('#way').innerText()),'one tap changes to Fewer changes');await p.reload();await p.waitForFunction(()=>window.LX,null,{timeout:30000});p.ok(/Fewer changes/.test(await p.locator('#way').innerText()),'Fewer changes is remembered');
  await p.context().close();
  // long names wrap instead of being cut, and nothing is wider than the screen
  for(const x of ['s','l']){p=await open(t,{ls:{'lin-text':x},opt:{viewport:{width:360,height:640}}});const id=await p.evaluate(()=>Object.values(LX.ST).filter(s=>!s.hide).sort((a,b)=>(b.en+b.zh+b.zh).length-(a.en+a.zh+a.zh).length)[0].id);await p.trip(id,'GZ:公园前');
   const w=await p.evaluate(()=>{const n=document.querySelector('.field.from .nm');return n.scrollWidth<=n.clientWidth+1&&n.scrollHeight<=n.clientHeight+2&&document.documentElement.scrollWidth<=360});p.ok(w,'the longest station name fits at 360, '+x+': '+id);if(x==='l')await p.shot('long');await p.context().close()}};

// put downloads in place without going through the download page
const packs=async(p,ids)=>{await p.evaluate(async ids=>{for(const i of ids)await LX.IDB.put(await (await fetch('packs/'+i+'.json')).json())},ids);await p.reload();await p.waitForFunction(()=>window.LX,null,{timeout:30000})};
// trips by number of rides
const RIDES=[['GZ:体育西路','GZ:广州塔'],['GZ:广州南站','GZ:广州塔'],['GZ:西塱','FS:三山新城北'],['GZ:体育西路','SZ:机场'],['GZ:五羊邨','HK:澤豐'],['GZ:滘口','HK:葵興']];
P.t4=async t=>{
  let p=await open(t);const A=()=>p.evaluate(()=>{const v=e=>!!e&&e.checkVisibility({contentVisibilityAuto:true}),q=s=>document.querySelector('#res '+s);return {an:q('.an')&&q('.an').innerText.replace(/\s+/g,' '),lab:q('.strip')&&q('.strip').getAttribute('aria-label'),b:[...document.querySelectorAll('#res .strip b')].map(x=>x.innerText.trim()||(x.querySelector('svg')?'icon':'')),tf:q('details.times')&&q('details.times').textContent,open:q('details.times')&&q('details.times').open,fareSeen:[...document.querySelectorAll('#res details.times .fare')].some(v),txt:document.getElementById('res').innerText}});
  await p.selectOption('#when','dep');await p.fill('#wt','09:30');await p.dispatchEvent('#wt','change');
  await p.trip('GZ:广州南站','GZ:广州塔');let a=await A();await p.shot('two');
  p.ok(/^\d+ ?min/.test(a.an)&&/1 change\b/.test(a.an)&&/10 stops/.test(a.an)&&/¥6/.test(a.an),'time, changes, stops and fare: '+a.an);
  p.ok(/09:30/.test(a.an)&&/Arrive \d\d:\d\d/.test(a.an),'leaving and arriving times');
  p.ok(a.b.join()==='7,3','the diagram shows Lines 7 and 3: '+a.b);p.ok(/Line 7/.test(a.lab)&&/Line 3/.test(a.lab)&&/Hanxi/.test(a.lab)&&/Canton Tower/.test(a.lab)&&/stops/.test(a.lab),'the diagram can be read out: '+a.lab);
  p.ok(/Guangzhou\/Foshan metro ≈ ¥6/.test(a.tf)&&!a.open&&!a.fareSeen,'the full fare is under Times and fares');p.ok(/Arrive at Canton Tower/.test(a.tf)&&/Line 7/.test(a.tf),'and so are the times along the way');
  await p.trip('GZ:体育西路','SZ:机场');a=await A();await p.shot('four');p.ok(/^\d+ ?h ?\d+ ?min/.test(a.an),'a long trip shows hours and minutes: '+a.an);p.ok(a.b.length>=4&&a.b.includes('icon'),'four rides or more, the train as a picture: '+a.b);p.ok(/from ¥75/.test(a.an),'fares in the same money are added up, "from" when a line costs extra');p.ok(/Railway 12306/.test(a.txt)&&/before departure/.test(a.txt),'train times note still there');
  // fares that can't be added up are not
  const f=await p.evaluate(()=>['Guangzhou/Foshan metro ≈ ¥7 · train ≈ ¥80 (2nd class)','train ≈ ¥80 (2nd class) · MTR ≈ HK$12','ferry ≈ HK$175','bridge bus ≈ HK$65 / ¥60 · MTR ≈ HK$12','Beijing metro ≈ ¥5 + Capital Airport Express ¥25','tram ≈ own sightseeing fare','Macau LRT ≈ MOP 6','Hong Kong tram ≈ HK$3.3','—'].map(LX.fareShort));
  p.ok(JSON.stringify(f)===JSON.stringify(['about ¥87','about ¥80 + HK$12','about HK$175','','','','about MOP 6','about HK$3.3','']),'fare in short: '+JSON.stringify(f));
  // warnings without opening anything
  await p.fill('#wt','03:10');await p.dispatchEvent('#wt','change');await p.trip('GZ:广州南站','GZ:广州塔');p.ok(await p.isVisible('#res .warnbox')&&/Check the time/.test(await p.locator('#res .warnbox').innerText()),'Check the time is in view');
  await p.selectOption('#when','arr');await p.fill('#wt','18:00');await p.dispatchEvent('#wt','change');await p.waitForTimeout(60);a=await A();p.ok(/Leave by \d\d:\d\d/.test(a.an)&&/18:00/.test(a.an)&&/spare/.test(a.an),'Arrive by: '+a.an);
  await p.selectOption('#when','now');
  // other ways, and the three buttons
  await p.trip('GZ:陈家祠','SZ:红山');const n=await p.locator('[data-alt]').count();const x=(await A()).lab;p.ok(n>1,'other ways to go: '+n);await p.locator('[data-alt]').nth(1).click();await p.waitForTimeout(80);p.ok((await A()).lab!==x&&await p.locator('[data-alt]').nth(1).getAttribute('aria-pressed')==='true','another way changes the trip');
  p.ok(await p.evaluate(()=>['[data-guide]','[data-staffdest]','[data-share]'].every(s=>{const r=document.querySelector('#res .tools '+s).getBoundingClientRect();return r.height>=44&&r.width>=44})),'guide, staff and share buttons');
  await p.trip('HK:羅湖','SZ:罗湖');a=await A();p.ok(!a.b.length&&/min/.test(a.an),'a walk over the border has no empty diagram: '+a.an);
  await p.context().close();
  // everything stays on the page, for 1 to 6 rides and more, and with names instead of numbers
  await Promise.all(['s','l'].map(async z=>{const p=await open(t,{ls:{'lin-text':z},opt:{viewport:{width:360,height:740}}});await packs(p,['BJ']);
   for(const [i,r] of [...RIDES,['HK:柏架山道','GZ:白云东平'],['GZ:鹤边','HK:黃泥涌道'],['GZ:北师大实验学校','GZ:广州塔'],'BJ','BJ2'].entries()){let q=r;
    if(typeof r==='string')q=await p.evaluate(k=>{const L=LX.LN[k==='BJ'?'BJCP':'BJSDJ'],M=LX.LN[k==='BJ'?'BJYZ':'BJDXJ'];return [L.st[0],M.st[M.st.length-1]]},r);
    await p.trip(q[0],q[1]);const o=await p.evaluate(()=>{const s=document.querySelector('#res .strip');if(!s)return {bad:['no diagram']};const W=innerWidth,bad=[],b=[...s.querySelectorAll('b')],R=b.map(e=>e.getBoundingClientRect());
     for(const e of document.querySelectorAll('#res .an *,#res .strip,#res .strip *,#res .ends *,#res .chg *')){const r=e.getBoundingClientRect();if(r.width&&(r.left<0||r.right>W+.5))bad.push(e.tagName+' '+Math.round(r.left)+'-'+Math.round(r.right))}
     R.forEach((r,i)=>{if(i&&!s.classList.contains('many')&&r.left<R[i-1].right-.5)bad.push('badges '+i+' touch');if(b[i].scrollWidth>b[i].clientWidth+1)bad.push('badge '+b[i].innerText+' cut')});if(document.documentElement.scrollWidth>W)bad.push('sideways');
     return {bad,n:b.length,rides:LX.trips(...JSON.parse(localStorage.getItem('gzsz-metro')).recent[0],0)[0].legs.filter(l=>l.line).length,row:s.classList.contains('many'),t:b.map(x=>x.innerText.trim()).join()}});
    p.ok(!o.bad.length&&o.n>0&&o.n===o.rides,`fits at 360, ${z}, ${o.n} rides${o.row?' in a row':''}: ${o.t} ${o.bad}`);if([3,5,7,8].includes(i))await p.shot('w'+z+i)}
   await p.context().close()}))};

// one trip for every kind of step, and what must be on the page for it
const KINDS=[
 ['ride+change',['GZ:广州南站','GZ:广州塔'],['ride','change','arrive'],[/Start at Guangzhou South 广州南站/,/Take Line 7 and get in the train that says toward .+ \(往 .+\)/,/Ride \d+ stops?, about \d+ min/,/Get off at Hanxi Changlong 汉溪长隆/,/The first stop after you get on should be/,/going the wrong way/,/Change at Hanxi Changlong 汉溪长隆/,/换乘 3号线/,/Show the \d+ stops? in between/,/You have arrived/,/到达/,/Which exit\? 出口/,/Station tip:/]],
 ['loop',['GZ:石围塘','GZ:冼村'],['ride'],[/Take the train shown as/,/(Outer|Inner) circle \((anti)?clockwise\) [外内]环/]],
 ['rail first',['GZ:广州南站','SZ:福田'],['enter','rail','exit','arrive'],[/国铁 \/ 火车站/,/出发/,/Ticket and ID check, then security/,/Take a train that stops at Futian 福田/,/ride is about \d+ min/i,/about ¥80 \(2nd class\)/,/every .+ min/,/Railway 12306/,/出站 Exit/,/地铁 Metro/]],
 ['ferry',['HK:葵芳','MO:橫琴'],['enter','rail','exit'],[/Check in, then immigration and security \(allow \d+ minutes\)/,/departures? about every \d+ min/i,/Through immigration at/,/Ferry/]],
 ['bus',['T:香港口岸','HK:東涌'],['bus','arrive'],[/Take the bus to Tung Chung 東涌 \(about \d+ min\)/]],
 ['border',['HK:羅湖','SZ:罗湖'],['border','arrive'],[/Cross the border from Lo Wu 羅湖 to Luohu 罗湖/,/in Shenzhen/]],
 ['bridge bus, city',['MO:關閘','HK:東涌'],['city','rail','bus'],[/Take a bus or taxi to .+\(about \d+ min\)/,/bridge|Bridge/]],
 ['taxi',['R:淮安东','HUA:古末口'],['taxi','arrive'],[/Take a DiDi, taxi or local bus to .+ \(about \d+ min\)/]],
 ['walk',['GZ:中大','GZ:中大南门'],['walk','arrive'],[/Walk to .+中大南门 \(about \d+ min\)/]],
 ['station change',['R:苏州','R:苏州北'],['xfer','arrive'],[/Change stations: Suzhou → Suzhou North railway station 苏州北站 by metro or DiDi \(allow about 30 min\)/]],
 ['light rail',['HK:青松','DG:市民中心'],['ride','enter','rail','exit','change','arrive'],[/Hong Kong and mainland immigration/]]];
P.t5=async t=>{
  const note=JSON.stringify({t:Date.now(),doc:{notices:[{id:'x',city:'GZ',lines:['GZ3'],from:'2020-01-01',to:'2099-01-01',en:'Test notice on Line 3.',zh:'测试'}]}});
  // the text of every kind of step, and the shape of the list
  await Promise.all([['s','side',390,'light'],['l','side',360,'dark'],['s','gap',360,'dark'],['l','gap',390,'light']].map(async([z,ln,w,th])=>{const tag=`${ln}, ${z}, ${w}, ${th}`;
   const p=await open(t,{ls:{'lin-text':z,'lin-line':ln,'lin-theme':th},opt:{viewport:{width:w,height:740}}});await p.route('**/notices.json*',r=>r.abort());await packs(p,['CNR','HUA']);
   for(const [n,q,kinds,want] of KINDS){await p.trip(...q);
    const o=await p.evaluate(()=>{const R=e=>e.getBoundingClientRect(),bad=[],ol=document.querySelector('#res ol.steps');if(!ol)return {bad:['no steps'],txt:'',k:[],rides:0,cards:0};
      const cards=[...ol.querySelectorAll('.card')].map(R),ps=[...ol.querySelectorAll('.ra i')].filter(e=>R(e).height>0);
      for(const e of ps){const r=R(e);for(const c of cards)if(r.right>c.left+.5&&r.left<c.right-.5&&r.bottom>c.top+.5&&r.top<c.bottom-.5)bad.push(e.className+' runs into a board')}
      if(!ps.length)bad.push('no line');
      const seg=ps.filter(e=>e.matches('.s,.d')).map(e=>[R(e).top,R(e).bottom,e.className]).sort((a,b)=>a[0]-b[0]);const gap=document.documentElement.dataset.line==='gap';
      for(let i=1;i<seg.length;i++){const d=seg[i][0]-seg[i-1][1],over=gap&&cards.some(c=>c.top>=seg[i-1][1]-1&&c.bottom<=seg[i][0]+1);if(!over&&(d<-.6||d>2))bad.push(`gap of ${d.toFixed(1)}px between ${seg[i-1][2]} and ${seg[i][2]}`)}
      if(document.documentElement.scrollWidth>innerWidth)bad.push('sideways');for(const e of ol.querySelectorAll('*')){const r=R(e);if(r.width&&r.right>innerWidth-8)bad.push(e.tagName+'.'+e.className+' too wide')}
      const g=JSON.parse(localStorage.getItem('gzsz-metro')),tr=LX.trips(g.from,g.to,0)[0];
      return {bad:[...new Set(bad)],k:LX.stepsOf(tr,g.to).map(s=>s.k),cards:cards.length,rides:tr.legs.filter(l=>l.line&&LX.LN[l.line].kind!=='bus').length,txt:ol.textContent.replace(/\s+/g,' '),seen:ol.innerText.replace(/\s+/g,' ')}});
    p.ok(kinds.every(k=>o.k.includes(k)),`${n} [${tag}] has ${kinds}`);const miss=want.filter(x=>!x.test(o.txt));p.ok(!miss.length,`${n} [${tag}] all the instructions are there ${miss}`);
    p.ok(!o.bad.length,`${n} [${tag}] the line stays outside the boards and joins up ${o.bad.slice(0,4)}`);p.ok(o.cards===o.rides+1,`${n} [${tag}] a card for each ride and the arrival: ${o.cards}`);
    if(n==='ride+change')p.ok(!/undefined|null|NaN|\*\*/.test(o.seen)&&/换乘 3号线/.test(o.seen),`${n} [${tag}] change text can be seen`);
    if(['ride+change','light rail'].includes(n)){await p.evaluate(()=>{const e=document.querySelector('ol.steps');scrollTo(0,e.getBoundingClientRect().top+scrollY-70)});await p.shot(`${ln}_${z}_${n==='light rail'?'rail':'metro'}`)}}
   await p.context().close()}));
  let p=await open(t,{ls:{'lin-notices':note},go:false});await p.route('**/notices.json*',r=>r.abort());await p.goto(U);await p.waitForFunction(()=>window.LX,null,{timeout:30000});await p.trip('GZ:广州南站','GZ:广州塔');
  const at=await p.evaluate(()=>[...document.querySelectorAll('ol.steps>li')].map(l=>l.querySelectorAll('.notice').length+(l.querySelector('.card')?'c':'')));p.ok(at.join()==='0c,0,1c,0,0c'||at.join()==='0c,0,1c,0,1c','a notice about Line 3 is on the Line 3 card, once: '+at);
  // the setting changes it at once
  await p.evaluate(()=>LX.setSet('line','gap'));p.ok(await p.evaluate(()=>{const c=document.querySelector('ol.steps .card').getBoundingClientRect();return c.left<=17}),'Between the boards: boards use the full width');
  // dark: every line colour shows against the page
  const cs=await p.evaluate(()=>[...new Set(LX.D.lines.map(l=>l.color))].map(c=>[c,LX.lite(c)]));const hx=c=>[1,3,5].map(i=>parseInt(c.slice(i,i+2),16));const low=cs.filter(([c,e])=>ratio(hx(e),[12,14,17])<3||ratio(hx(e),[24,27,32])<3);
  p.ok(!low.length&&cs.length>20,`${cs.length} line colours, 3:1 or better in dark ${low}`);await p.context().close()};

// real fingers: one or two touch points moved in steps
const hands=async p=>{const cdp=await p.context().newCDPSession(p),T=(type,pts)=>cdp.send('Input.dispatchTouchEvent',{type,touchPoints:pts.map(([x,y],id)=>({x,y,id}))});
    p.vb=()=>p.$eval('#map',e=>e.getAttribute('viewBox').split(' ').map(Number));p.y=()=>p.evaluate(()=>Math.round(scrollY));
    // a tap returns before the browser has made the click of it: wait until the map has changed (or 3 s, and the check says so)
    p.tapv=async q=>{const a=await p.$eval('#map',e=>e.getAttribute('viewBox'));await p.tap(q);await p.waitForFunction(a=>document.getElementById('map').getAttribute('viewBox')!==a,a,{timeout:3000}).catch(()=>{})};
    p.drag=async(x,y,X,Y)=>{await T('touchStart',[[x,y]]);for(let i=1;i<=6;i++)await T('touchMove',[[x+(X-x)*i/6,y+(Y-y)*i/6]]);await T('touchEnd',[]);await p.waitForTimeout(150)};
    p.pinch=async(x,y,a,b)=>{await T('touchStart',[[x-a,y],[x+a,y]]);for(let i=1;i<=6;i++){const d=a+(b-a)*i/6;await T('touchMove',[[x-d,y],[x+d,y]])}await T('touchEnd',[]);await p.waitForTimeout(150)};
    // the part of the map that can be seen, and whether the whole trip is inside it
    p.see=()=>p.evaluate(()=>{const R=e=>e.getBoundingClientRect(),w=R(document.getElementById('mapwrap')),mp=document.querySelector('.plan').dataset.mp,full=document.documentElement.classList.contains('mapfull');let a=w.top,b=w.bottom;if(mp==='behind'&&!full){a=R(document.getElementById('f')).bottom;b=R(document.getElementById('res')).top}
      const r=[...document.querySelectorAll('#map g#route polyline')].map(R),t=r.length?[Math.min(...r.map(x=>x.left)),Math.min(...r.map(x=>x.top)),Math.max(...r.map(x=>x.right)),Math.max(...r.map(x=>x.bottom))]:null;
      return {mp,h:Math.round(b-a),w:Math.round(w.width),l:w.left,a,b,big:t?Math.max((t[2]-t[0])/w.width,(t[3]-t[1])/(b-a)):0,in:!!t&&t[0]>=w.left&&t[2]<=w.right&&t[1]>=a-1&&t[3]<=b+1}});
    // tap a station that isn't an end of the trip
    p.tapStation=async()=>{const q=await p.evaluate(()=>{const mp=document.querySelector('.plan').dataset.mp,full=document.documentElement.classList.contains('mapfull'),w=document.getElementById('mapwrap').getBoundingClientRect(),f=document.getElementById('f').getBoundingClientRect(),z=document.getElementById('res').getBoundingClientRect(),a=mp==='behind'&&!full?f.bottom:w.top+(full?150:0),b=mp==='behind'&&!full?z.top:w.bottom;
      for(const c of document.querySelectorAll('#net .stn.big')){const r=c.getBoundingClientRect(),x=r.left+r.width/2,y=r.top+r.height/2;if(x>w.left+20&&x<w.right-80&&y>a+14&&y<Math.min(b,innerHeight-90)-14&&document.elementFromPoint(x,y)?.closest('#map'))return [x,y,c.dataset.s]}return null});
      if(!q)return null;await p.touchscreen.tap(q[0],q[1]);await p.waitForTimeout(80);return q}};
P.t6=async t=>{
  await Promise.all([['behind','s',390],['top','m',390],['end','l',360]].map(async([m,z,w])=>{const p=await open(t,{ls:{'lin-map':m,'lin-text':z},opt:{viewport:{width:w,height:740}}});await hands(p);
    for(const q of [['GZ:广州南站','GZ:广州塔'],['GZ:体育西路','SZ:机场'],['GZ:陈家祠','GZ:机场北']]){await p.trip(...q);const s=await p.see();p.ok(s.mp===m&&s.h>=100&&s.in&&s.big>.45,`${m}: the whole trip fits in the map that can be seen: ${q} ${JSON.stringify(s)}`)}
    await p.trip('GZ:广州南站','GZ:广州塔');if(m!=='behind')await p.evaluate(()=>scrollTo(0,document.getElementById('mapwrap').getBoundingClientRect().top+scrollY-200));await p.waitForTimeout(80);await p.shot(m);
    const ord=await p.evaluate(()=>{const y=s=>document.querySelector(s).getBoundingClientRect().top;return [y('#res .an'),y('#mapwrap'),y('#res ol.steps'),y('#f')]});
    p.ok(m==='behind'?ord[1]<=ord[3]&&ord[3]<ord[0]:m==='top'?ord[0]<ord[1]&&ord[1]<ord[2]:ord[1]>ord[2],`${m}: the map is in its place`);
    const v=await p.see(),x=v.l+v.w/2-30,y=(v.a+v.b)/2,a=await p.vb(),y0=await p.y();await p.drag(x,y,x+60,y-20);const b=await p.vb();p.ok(Math.abs(b[0]-a[0])>.5&&Math.abs(b[2]-a[2])<.01&&await p.y()===y0,`${m}: one finger moves the map, the page stays`);
    await p.pinch(x,y,20,60);const c=await p.vb();p.ok(c[2]<b[2]*.6&&await p.y()===y0,`${m}: two fingers zoom in, the page stays`);
    await p.evaluate(()=>{const e=document.querySelector('#res ol.steps .card .tx');scrollTo(0,e.getBoundingClientRect().top+scrollY-300)});await p.waitForTimeout(60);const y1=await p.y();await p.drag(200,520,200,260);p.ok(await p.y()>y1+80,`${m}: dragging the trip scrolls the page`);await p.waitForTimeout(500);
    await p.trip('GZ:广州南站','GZ:广州塔');await p.evaluate(m=>scrollTo(0,m==='behind'?0:document.getElementById('mapwrap').getBoundingClientRect().top+scrollY-200),m);await p.waitForTimeout(400);
    const s=await p.tapStation();p.ok(!!s&&await p.locator('.pop [data-p]').count()===2,`${m}: tapping a station opens Start here / Go here: ${s}`);await p.shot(m+'_pop');
    p.ok(await p.evaluate(()=>{const r=document.querySelector('.pop').getBoundingClientRect(),n=document.querySelector('nav').getBoundingClientRect(),h=document.querySelector('header').getBoundingClientRect();return r.left>=0&&r.right<=innerWidth&&r.top>=h.bottom&&r.bottom<=n.top&&[...document.querySelectorAll('.pop button')].every(b=>{const q=b.getBoundingClientRect();return q.height>=44&&document.elementFromPoint(q.left+q.width/2,q.top+q.height/2)===b})}),`${m}: the popup is not cut off`);
    await p.tap('.pop [data-p=to]');await p.waitForTimeout(120);p.ok(await p.evaluate(id=>JSON.parse(localStorage.getItem('gzsz-metro')).to===id&&!document.querySelector('.pop'),s[2]),`${m}: Go here plans the trip`);
    // full screen
    await p.trip('GZ:广州南站','GZ:广州塔');await p.evaluate(m=>scrollTo(0,m==='behind'?0:document.getElementById('mapwrap').getBoundingClientRect().top+scrollY-200),m);await p.waitForTimeout(60);const ys=await p.y();await p.tap('#mapfull');await p.waitForTimeout(150);await p.shot(m+'_full');
    const f=await p.evaluate(()=>{const v=s=>{const e=document.querySelector(s),r=e&&e.getBoundingClientRect();return !!r&&r.width>=44&&r.height>=44&&document.elementFromPoint(r.left+r.width/2,r.top+r.height/2)?.closest(s)===e},w=document.getElementById('mapwrap').getBoundingClientRect();return {btn:['#mapx','#zin','#zout','#zfit'].map(v),city:v('.mapbar .cbtn'),cover:w.top===0&&w.left===0&&Math.round(w.bottom)===innerHeight&&Math.round(w.right)===innerWidth,title:document.getElementById('maptt').innerText,foc:document.activeElement.id}});
    p.ok(f.btn.every(Boolean)&&f.city&&f.cover&&/Guangzhou South.*Canton Tower/.test(f.title)&&f.foc==='mapx',`${m}: full screen has close, zoom, whole trip, cities and a title ${JSON.stringify(f)}`);
    const u=await p.see();p.ok(u.in&&u.big>.5,`${m}: the whole trip fits in full screen ${JSON.stringify(u)}`);const F=await p.vb();await p.pinch(190,450,30,110);await p.drag(200,450,260,520);const G=await p.vb();p.ok(G[2]<F[2]*.5,`${m}: pinch and drag work in full screen`);await p.waitForTimeout(400);await p.tapv('#zout');const O=await p.vb();p.ok(O[2]>G[2]*1.3,`${m}: − zooms out ${G[2].toFixed(1)} ${O[2].toFixed(1)}`);await p.tapv('#zin');await p.tapv('#zfit');const I=await p.vb();p.ok(I.every((x,i)=>Math.abs(x-F[i])<.5),`${m}: whole trip comes back`);
    const g=await p.tapStation();p.ok(!!g&&await p.locator('.pop [data-p=from]').isVisible(),`${m}: tapping a station works in full screen`);await p.tap('.pop [data-p=from]');await p.waitForTimeout(100);p.ok(await p.evaluate(id=>JSON.parse(localStorage.getItem('gzsz-metro')).from===id,g[2]),`${m}: Start here works in full screen`);
    await p.tap('.mapbar .cbtn');await p.tap('#cpop [data-cgo=SZ]');await p.waitForTimeout(60);p.ok((await p.vb())[0]!==I[0],`${m}: city buttons work`);
    if(m==='top')await p.keyboard.press('Escape');else await p.tap('#mapx');await p.waitForTimeout(150);p.ok(await p.evaluate(()=>!document.documentElement.classList.contains('mapfull')&&document.activeElement.id==='mapfull'&&!document.querySelector('.mapbar').checkVisibility())&&await p.evaluate(()=>{const r=document.getElementById('mapfull').getBoundingClientRect();return r.top>62&&r.bottom<innerHeight})&&(m!=='behind'||Math.abs(await p.y()-ys)<3)&&(await p.see()).in,`${m}: closing gives the page and the trip map back ${ys} ${await p.y()} ${JSON.stringify(await p.see())} ${await p.evaluate(()=>document.activeElement.id)}`);
    await p.click('#t-lines');await p.locator('.lcard summary').first().click();await p.locator('.lcard[open] [data-st]').nth(3).click();await p.waitForTimeout(200);p.ok(await p.evaluate(()=>{const e=document.querySelector('.pop');if(!e||!document.querySelector('#t-route[aria-selected=true]'))return false;const r=e.getBoundingClientRect();return r.top>0&&r.bottom<innerHeight}),`${m}: Lines, tap a stop: the map popup opens`);await p.shot(m+'_stop');
    await p.context().close()}));
  // messages instead of a trip, moving the map from the menu, Easy view, a bigger screen
  let p=await open(t);await hands(p);await p.trip('GZ:公园前','GZ:公园前');let o=await p.evaluate(()=>({m:document.querySelector('#res .empty').innerText,gap:document.getElementById('res').getBoundingClientRect().top-document.getElementById('f').getBoundingClientRect().bottom}));p.ok(/same station/.test(o.m)&&o.gap<40,'same station: a message and no empty strip '+JSON.stringify(o));
  await p.trip('GZ:广州南站','GZ:广州塔');await p.click('#gear');for(const m of ['top','end','behind']){await p.click(`#sheet [data-set=map][data-v=${m}]`);await p.waitForTimeout(100);const s=await p.see();p.ok(s.mp===m&&s.in,'changing Map in the menu moves it at once: '+m)}
  const w0=await p.see();await p.click('#sheet [data-set=text][data-v=l]');await p.waitForTimeout(120);const w1=await p.see();p.ok(w1.in&&w1.h>=100,'larger text: the trip still fits the strip '+w1.h);await p.click('#sheet [data-done]');
  const k0=await p.vb();for(let i=0;i<4;i++){await p.setViewportSize({width:390,height:i%2?740:700});await p.waitForTimeout(60)}const k1=await p.vb();p.ok(Math.abs(k1[2]-k0[2])<k0[2]*.03,'the map keeps its size when the browser bar comes and goes');
  await p.click('#gear');await p.click('#easybtn');await p.click('#sheet [data-done]');p.ok(!await p.isVisible('#mapwrap'),'Easy view has no map until asked');await p.click('#mapbtn');await p.waitForTimeout(100);p.ok(await p.isVisible('#mapwrap')&&(await p.see()).in,'Show map in Easy view');await p.context().close();
  p=await open(t,{opt:{viewport:{width:1200,height:800},isMobile:false,hasTouch:false}});await p.trip('GZ:广州南站','GZ:广州塔');await p.shot('wide');
  o=await p.evaluate(()=>{const R=s=>document.querySelector(s).getBoundingClientRect();return {two:R('#mapwrap').left>R('#f').right,h:R('#mapwrap').height,city:document.querySelector('.mapbar').checkVisibility(),side:document.documentElement.scrollWidth<=innerWidth}});p.ok(o.two&&o.h>400&&o.city&&o.side,'1200px: two columns '+JSON.stringify(o));await p.click('#gear');p.ok(!await p.locator('.setmap').isVisible(),'1200px: no Map setting');await p.context().close()};

P.t7=async t=>{
  const S=p=>p.evaluate(()=>{const o=document.getElementById('ovl'),q=x=>o.querySelector(x),R=e=>e&&e.getBoundingClientRect(),n=R(q('#gn')),b=R(q('#gb')),W=innerWidth,H=innerHeight,sw=q('#gsw'),c=sw?sw.children[Math.round(sw.scrollLeft/sw.clientWidth)]:o;return {tabs:[...o.querySelectorAll('[data-gt]')].map(e=>e.innerText.trim()||e.getAttribute('aria-label')),cur:[...o.querySelectorAll('[data-gt]')].findIndex(e=>e.getAttribute('aria-current')==='step'),txt:c.innerText.replace(/\s+/g,' '),
    fit:!!n&&!!b&&n.bottom<=H&&n.height>=48&&b.height>=48&&[...o.querySelectorAll('[data-gt],#ox')].every(e=>{const r=R(e);return r.height>=44&&r.width>=36})&&[...c.querySelectorAll('*')].every(e=>{const r=R(e);return !r.width||(r.left>=-.5&&r.right<=W+.5)}),cover:!!R(q('.ovl'))&&R(q('.ovl')).height>=H}});
  const nx=async p=>{await p.click('#gn');await p.waitForTimeout(450)};
  await Promise.all([['s',390,'light'],['l',360,'dark']].map(async([z,w,th])=>{const p=await open(t,{ls:{'lin-text':z,'lin-theme':th},opt:{viewport:{width:w,height:680}}});await packs(p,['CNR','HUA']);await p.evaluate(()=>{window.said=[];speechSynthesis.speak=u=>said.push(u.text)});
    await p.trip('GZ:广州南站','GZ:广州塔');await p.click('[data-guide]');let s=await S(p);await p.shot('guide_'+z);
    p.ok(s.tabs.length===3&&/7/.test(s.tabs[0])&&/3/.test(s.tabs[1])&&/Exit/.test(s.tabs[2])&&s.cur===0,`${z}: a tab per ride and Exit: ${s.tabs}`);p.ok(s.fit&&s.cover,`${z}: fits, buttons in view`);p.ok(/燕山/.test(s.txt)&&/Yanshan/.test(s.txt)&&/汉溪长隆/.test(s.txt)&&/Right train\?/.test(s.txt),`${z}: the board, where to get off and the right-train check`);
    await p.click('[data-say]');p.ok((await p.evaluate(()=>said)).some(x=>/Take Line 7/.test(x)),`${z}: Read aloud`);
    await nx(p);s=await S(p);p.ok(/Ride 2 of 2/.test(s.txt)&&s.cur===1&&s.fit,`${z}: Next goes to the next ride`);await p.click('#gb');await p.waitForTimeout(450);p.ok((await S(p)).cur===0,`${z}: Back`);
    await p.click('[data-gt] >> nth=2');await p.waitForTimeout(700);s=await S(p);p.ok(/You have arrived/.test(s.txt)&&/Which exit\?/.test(s.txt)&&s.cur===2&&s.fit,`${z}: the Exit tab shows the exits`);await p.shot('exit_'+z);
    await p.click('[data-gt] >> nth=0');await p.waitForTimeout(700);await p.click('[data-staff]');const c=await S(p);await p.shot('staff_'+z);p.ok(c.cover&&/请问，去 汉溪长隆站 怎么走？/.test(c.txt)&&/我要坐 7号线，往 燕山 方向。/.test(c.txt)&&/谢谢！/.test(c.txt),`${z}: staff card words`);await p.click('#ox');p.ok(await p.locator('.ovl.guide').count()===1&&!await p.locator('.ovl.staff').count(),`${z}: closes, back in the guide`);await p.click('#ox');p.ok(!await p.locator('.ovl').count(),`${z}: and that closes too`);
    await p.click('[data-staffdest]');p.ok(/请问，去 广州塔站 怎么走？/.test((await S(p)).txt),`${z}: staff card for the destination`);await p.keyboard.press('Escape');p.ok(!await p.locator('.ovl').count(),`${z}: Escape closes`);
    await p.trip('GZ:鹤边','HK:黃泥涌道');await p.click('[data-guide]');s=await S(p);p.ok(s.tabs.length>=11&&s.fit,`${z}: many rides still fit: ${s.tabs.length}`);await p.click('#ox');
    // every kind of step can be opened without a mistake
    for(const [n,q] of KINDS){if(n==='station change')continue;await p.trip(...q);await p.click('[data-guide]');let bad=0;for(let i=0;i<60&&await p.locator('.ovl').count();i++){const x=await S(p);if(/undefined|null|NaN/.test(x.txt)||!x.fit||x.cur!==i)bad++;await p.evaluate(()=>{const a=document.querySelector('[data-gt][aria-current]').nextElementSibling;document.getElementById('gn').click();const w=document.getElementById('gsw');if(w&&a)w.scrollTo({left:w.clientWidth*+a.dataset.gt,behavior:'instant'})});await p.waitForTimeout(40)}p.ok(!bad&&!await p.locator('.ovl').count(),`${z}: guide from start to finish: ${n} ${bad}`)}
    // Easy view
    await p.trip('GZ:广州南站','GZ:广州塔');await p.click('#gear');await p.click('#easybtn');await p.click('#sheet [data-done]');const e=()=>p.evaluate(()=>({n:document.querySelectorAll('#res .ecard').length,z:getComputedStyle(document.querySelector('#res>*')).zoom,side:document.documentElement.scrollWidth<=innerWidth&&[...document.querySelectorAll('#res *')].every(x=>{const r=x.getBoundingClientRect();return !r.width||r.right<=innerWidth}),t:(document.querySelector('.ecard')||{innerText:''}).innerText}));
    let v=await e();await p.evaluate(()=>scrollTo(0,document.querySelector('.ecard').getBoundingClientRect().top+scrollY-80));await p.shot('easy_'+z);p.ok(v.n===1&&v.z==='1.24'&&v.side&&/Step 1 of/.test(v.t),`${z}: Easy view: one card, Large text ${v.z}`);await p.click('#en');v=await e();p.ok(/Step 2 of/.test(v.t),`${z}: next card`);await p.click('#eb');p.ok(/Step 1 of/.test((await e()).t),`${z}: back`);
    await p.click('#gear');await p.click('#easybtn');await p.click('#sheet [data-done]');v=await e();p.ok(!v.n&&v.z===(z==='l'?'1.24':'1'),`${z}: turning it off gives the old text size back ${v.z}`);await p.context().close()}))};

P.t8=async t=>{
  const EMO=/[\u{1F000}-\u{1FAFF}\u2B07\u2139\uFE0F]/u;
  // nothing past the right edge (except inside strips that scroll by design), and buttons big enough to tap
  const wide=(p,q)=>p.evaluate(q=>{const W=innerWidth,sc=e=>{for(let x=e.parentElement;x&&x!==document.body;x=x.parentElement)if(/auto|scroll|hidden/.test(getComputedStyle(x).overflowX))return true};const bad=[];if(document.documentElement.scrollWidth>W)bad.push('page '+document.documentElement.scrollWidth);
    for(const e of document.querySelectorAll(q+' *')){const r=e.getBoundingClientRect();if(!r.width||!e.checkVisibility())continue;if((r.right>W+.5||r.left<-.5)&&!sc(e))bad.push(e.tagName+'.'+(e.className.baseVal??e.className)+' '+Math.round(r.right));if(e.matches('button,summary,select,input:not([type=checkbox])')&&r.height<43.5)bad.push('small '+(e.id||e.innerText.slice(0,20))+' '+Math.round(r.height))}return bad.slice(0,6)},q);
  await Promise.all([
  (async()=>{for(const [z,w,th,co] of [['s',390,'light','crisp'],['l',360,'dark','round']]){const p=await open(t,{ls:{'lin-text':z,'lin-theme':th,'lin-corners':co},opt:{viewport:{width:w,height:740}}});
    await p.click('#t-help');await p.shot('help_'+z);const hs=await p.evaluate(()=>[...document.querySelectorAll('.hmenu [data-h]')].map(b=>[b.dataset.h,b.innerText,!!b.querySelector('.ic svg,.ic b')]));
    p.ok(hs.length===11&&hs.every(h=>h[2]&&!EMO.test(h[1])),`${z}: 11 topics, drawn icons ${hs.filter(h=>!h[2]).map(h=>h[0])}`);let bad=(await wide(p,'#help')).map(x=>'menu '+x);
    for(const [h] of hs){await p.click(`.hmenu [data-h=${h}]`);await p.waitForTimeout(h==='dl'||h==='offline'?250:30);const v=await p.evaluate(h=>document.getElementById('h-'+h).offsetHeight>80&&document.getElementById('hmenu').hidden&&document.querySelectorAll('.hsec:not([hidden])').length===1,h);if(!v)bad.push(h+' did not open');bad.push(...(await wide(p,'#h-'+h)).map(x=>h+' '+x));if(['pay','signs','dl','look'].includes(h))await p.shot('h_'+h+'_'+z);await p.click(`#h-${h} .hback`);if(!await p.isVisible('#hmenu'))bad.push(h+' no way back')}
    p.ok(!bad.length,`${z}: every topic opens, fits, and comes back: ${bad.slice(0,6).join(' | ')}`);
    const o=await p.evaluate(()=>{const o={tabs:{}};for(const e of document.querySelectorAll('nav,#lines,#maps,#rail,.hmenu'))o.tabs[e.id||e.className||e.tagName]=e.textContent;o.old=/buttons at the top/.test(document.body.textContent);return o});p.ok(!Object.values(o.tabs).some(x=>EMO.test(x)),`${z}: no emoji in the tabs and tiles`);p.ok(!o.old,`${z}: no mention of the old buttons at the top`);
    for(const n of ['lines','maps','rail']){await p.click('#t-'+n);await p.waitForTimeout(n==='maps'?700:120);if(n==='lines')await p.locator('.lcard summary').first().click();if(n==='rail')await p.locator('#raillist summary').first().click();await p.shot(n+'_'+z);const b=await wide(p,'#'+n);p.ok(!b.length,`${z}: ${n} fits ${b.join(' | ')}`)}
    await p.context().close()}})(),
  (async()=>{const p=await open(t);await p.click('#t-lines');const bad=[];let n=0;for(const c of ['GZ','FS','SZ','DG','HK','MO','R']){await p.click('.citysel2 .cbtn');await p.click(`#cpop [data-cgo=${c}]`);const r=await p.evaluate(()=>{for(const d of document.querySelectorAll('.lcard'))d.open=true;return [...document.querySelectorAll('.lcard')].map(d=>{const L=LX.LN[d.dataset.l],b=[...d.querySelectorAll('[data-st]')];return [d.dataset.l,!!L&&b.map(x=>x.dataset.st).join()===L.st.join()&&b.every((x,i)=>{const r=x.getBoundingClientRect(),q=i&&b[i-1].getBoundingClientRect();return r.height>=43.5&&(!i||r.top>=q.bottom-1)})&&b.every(x=>x.innerText.includes(LX.ST[x.dataset.st].zh)),d.querySelector('.no').offsetWidth>30]})});n+=r.length;bad.push(...r.filter(x=>!x[1]||!x[2]).map(x=>x[0]))}
    p.ok(n>=40&&!bad.length,`every one of ${n} line cards lists every stop, in order: ${bad.slice(0,5)}`);
    await p.click('.citysel2 .cbtn');await p.click('#cpop [data-cgo=GZ]');await p.locator('.lcard summary').nth(2).click();await p.locator('.lcard[open] [data-st]').nth(4).click();await p.waitForTimeout(250);p.ok(await p.isVisible('.pop'),'a stop opens its small popup on the Route tab');
    await p.click('#t-rail');await p.waitForTimeout(200);const k=await p.locator('#raillist summary').count();await p.locator('#raillist summary').nth(1).click();p.ok(await p.evaluate(()=>{const d=document.querySelector('#raillist details[open]');return /From/.test(d.innerText)&&/Route/.test(d.innerText)&&/Fare/.test(d.innerText)&&/¥|HK\$/.test(d.innerText)}),'a trip opens with from, to, route and fare');await p.locator('#raillist details[open] [data-pop]').click();await p.waitForTimeout(250);
    p.ok(k>=14&&await p.isVisible('#res .steps')&&/Central/.test(await p.inputValue('#to')),`Trains: ${k} trips, "Show directions" plans it`);
    await p.context().close()})(),
  (async()=>{for(const z of ['s','l']){const p=await open(t,{ls:{'lin-text':z}});await p.click('#t-maps');await p.waitForFunction(()=>document.getElementById('oload').hidden,null,{timeout:15000});await p.evaluate(()=>{const o=document.getElementById('ov').getBoundingClientRect();scrollTo(0,scrollY+o.top-70)});await p.waitForTimeout(100);await p.shot('viewer_'+z);
    const g=()=>p.evaluate(()=>{const o=document.getElementById('ov').getBoundingClientRect(),i=document.getElementById('oimg').getBoundingClientRect(),n=document.querySelector('nav').getBoundingClientRect(),b=document.getElementById('oin').getBoundingClientRect();return {x:i.x,y:i.y,w:i.width,o:[o.x,o.y,o.width,o.height],in:o.top>=60&&o.bottom<=n.top+2,out:o.width<=innerWidth,b:b.width>=44&&b.bottom<=n.top}});
    const a=await g();p.ok(a.in&&a.b,`${z}: the system map and its buttons fit between the header and the bar ${JSON.stringify(a.o)}`);const cx=a.o[0]+a.o[2]/2,cy=a.o[1]+a.o[3]/2;await p.mouse.move(cx,cy);await p.mouse.down();await p.mouse.move(cx+40,cy+30,{steps:4});await p.mouse.up();const b=await g();p.ok(Math.abs(b.x-a.x-40)<2&&Math.abs(b.y-a.y-30)<2,`${z}: it follows the finger exactly ${Math.round(b.x-a.x)},${Math.round(b.y-a.y)}`);
    await p.waitForTimeout(400);await p.click('#oin');const c=await g();p.ok(c.w>b.w*1.2,`${z}: the + button zooms`);await p.click('#ofit');p.ok(Math.abs((await g()).w-a.w)<2,`${z}: the fit button fits`);
    await p.click('#omsel .cbtn');await p.click('#cpop [data-cgo=MO]');p.ok(/Macau/.test(await p.innerText('#omsel .cbtn')),`${z}: another city`);await p.context().close()}})(),
  (async()=>{for(const [w,h] of [[390,740],[360,640]]){const p=await open(t,{ls:{'lin-setup':''},go:false,opt:{viewport:{width:w,height:h}}});await turn(async()=>{await p.goto(U);await p.waitForSelector('#sugo',{timeout:30000})});await p.shot('setup_'+w);
    const bad=await wide(p,'#setup');p.ok(!bad.length,`${w}: setup fits ${bad.join(' | ')}`);p.ok(await p.evaluate(()=>{const s=document.getElementById('setup');return ['text','corners'].every(k=>s.querySelectorAll(`[data-set=${k}]`).length===3)&&s.querySelectorAll('[data-th]').length===3&&s.querySelectorAll('[data-ix]').length===6&&!!s.querySelector('[data-pv]')}),`${w}: text size, corners, light or dark, animation, regions`);
    await p.click('#setup [data-set=text][data-v=l]');await p.click('#setup [data-set=corners][data-v=round]');await p.click('#setup [data-th=dark]');const z=await p.evaluate(()=>getComputedStyle(document.querySelector('.su')).zoom);p.ok(z==='1.24',`${w}: the text grows at once ${z}`);await p.shot('setup2_'+w);const b2=await wide(p,'#setup');p.ok(!b2.length,`${w}: still fits at Large ${b2.join(' | ')}`);
    await p.click('#sugo');await p.waitForTimeout(200);await p.reload();await p.waitForFunction(()=>window.LX,null,{timeout:30000});p.ok(await p.evaluate(()=>{const d=document.documentElement.dataset;return !d.setup&&d.text==='l'&&d.corners==='round'&&d.theme==='dark'}),`${w}: the choices stick`);
    await p.click('#t-help');await p.click('[data-h=look]');await p.click('#opset');p.ok(await p.isVisible('#sheet [data-set=map]'),`${w}: Help > Appearance opens the settings`);await p.click('#sheet [data-done]');await p.click('#resetup');p.ok(await p.evaluate(()=>document.querySelector('#setup [data-set=text][data-v=l]').getAttribute('aria-pressed')==='true'&&document.querySelector('#setup [data-th=dark]').getAttribute('aria-pressed')==='true'),`${w}: setup again shows what is chosen`);await p.context().close()}})()])};

// what the review found
P.t9=async t=>{
  const E=e=>{const m='stopped: '+e.message.split('\n').slice(0,2).join(' ');errs.push(t+' '+m);console.log('FAIL '+t+' '+m)};
  // Safari on iPhone reports the box of enlarged (zoom) text divided by the zoom; do the same here
  const safari=()=>{const o=Element.prototype.getBoundingClientRect;Element.prototype.getBoundingClientRect=function(){const r=o.call(this);let z=1;for(let x=this;x&&x.nodeType===1;x=x.parentElement)z*=parseFloat(getComputedStyle(x).zoom)||1;return new DOMRect(r.x/z,r.y/z,r.width/z,r.height/z)}};
  const kb=h=>{const v=new EventTarget();Object.assign(v,{height:h,offsetTop:0,width:innerWidth,offsetLeft:0,scale:1});Object.defineProperty(window,'visualViewport',{value:v,configurable:true})};
  await Promise.all([
  (async()=>{for(const [w,z] of [[360,'l'],[390,'l'],[390,'m'],[390,'s']]){const p=await open(t,{ls:{'lin-text':z},opt:{viewport:{width:w,height:740}}});await p.trip('GZ:广州南站','SZ:光明城');
    const bad=await p.evaluate(()=>{const long=x=>Math.max(...x.split(/[ -]/).map(y=>y.length)),N=Object.values(LX.ST).filter(s=>!s.hide).sort((a,b)=>long(b.en)-long(a.en)).slice(0,60).map(s=>s.en).concat('Sanshanxinchengnanzhanxi'),bad=[];
      const past=(e,box)=>{const r=document.createRange();r.selectNodeContents(e);return [...r.getClientRects()].some(q=>q.right>box+.5||q.left<0)};
      for(const n of N){for(const e of document.querySelectorAll('#res .bd strong')){const h=e.innerHTML;e.textContent=n;if(past(e,e.getBoundingClientRect().right))bad.push('board '+n);e.innerHTML=h}
        for(const e of document.querySelectorAll('.field .nm')){const h=e.innerHTML;e.textContent=n;if(past(e,e.parentElement.querySelector('.clr').getBoundingClientRect().left))bad.push('field '+n);e.innerHTML=h}
        for(const e of document.querySelectorAll('#res .ends span,#res .leg h3')){const h=e.innerHTML;e.textContent=n;if(past(e,e.closest('.leg')?e.getBoundingClientRect().right:innerWidth-10))bad.push('end '+n);e.innerHTML=h}}
      return bad});p.ok(!bad.length,`${w} ${z}: long one-word names are never cut: ${bad.length} ${bad.slice(0,3)}`);if(z==='l')await p.shot('long_'+w);
    await p.click('[data-guide]');const g=await p.evaluate(()=>['.guide .bd strong','.gof em','.gst b'].every(q=>{const x=document.querySelector(q);if(!x)return q==='.gst b';x.textContent='Sanshanxinchengnanzhanxi';return x.scrollWidth<=x.clientWidth+1}));p.ok(g,`${w} ${z}: nor in the guide`);await p.context().close()}})().catch(E),
  (async()=>{for(const z of ['s','m','l']){const r=[];for(const s of [0,1]){const p=await open(t,{ls:{'lin-text':z},go:false});if(s)await p.addInitScript(safari);await p.goto(U);await p.waitForFunction(()=>window.LX,null,{timeout:30000});await p.trip('GZ:广州南站','GZ:广州塔');await p.waitForTimeout(150);const vb=await p.$eval('#map',e=>e.getAttribute('viewBox'));await p.click('#to');await p.keyboard.type('guang');await p.waitForTimeout(100);r.push(vb+' '+await p.$eval('.sug',e=>e.style.maxHeight+' '+e.style.top));if(s)await p.shot('safari_'+z);await p.context().close()}
    const p={ok:(v,m)=>{console.log((v?'ok   ':'FAIL ')+t+' '+m);if(!v)errs.push(t+' '+m)}},n=r.map(x=>x.match(/-?[\d.]+/g).map(Number));p.ok(n[0].every((v,i)=>Math.abs(v-n[1][i])<=Math.max(2,Math.abs(v)*.002)),`${z}: map and search list sit the same with Safari's way of measuring: ${r.join(' | ')}`)}})().catch(E),
  (async()=>{for(const [w,H,z,h,min] of [[390,740,'s',400,4],[390,740,'l',400,3],[390,740,'s',340,3],[390,740,'l',340,2],[360,640,'l',330,2]])for(const f of ['from','to']){const p=await open(t,{ls:{'lin-text':z},opt:{viewport:{width:w,height:H}},go:false});await p.addInitScript(kb,h);await p.goto(U);await p.waitForFunction(()=>window.LX,null,{timeout:30000});await hands(p);await p.trip('GZ:广州南站','GZ:广州塔');
    await p.click('#'+f);await p.waitForTimeout(60);await p.keyboard.type('guang');await p.waitForTimeout(120);
    const S=()=>p.evaluate(([h,f])=>{const q=document.querySelector('.sug');if(!q)return {n:-1};const r=q.getBoundingClientRect(),i=document.getElementById(f).getBoundingClientRect(),hd=document.querySelector('header').getBoundingClientRect().bottom;return {n:[...q.querySelectorAll('[data-i]')].filter(b=>{const x=b.getBoundingClientRect();return x.top>=r.top-1&&x.bottom<=Math.min(h,r.bottom)+1}).length,inp:i.top>=hd-1&&i.bottom<=r.top+4,low:r.bottom<=h+1,v:document.getElementById(f).value}},[h,f]);
    const a=await S();p.ok(a.n>=min&&a.inp&&a.low,`${w}x${H} ${z}, ${h}px left above the keyboard, ${f}: ${a.n} whole results, field in view ${JSON.stringify(a)}`);if(h===340)await p.shot(`kb_${z}_${f}`);
    if(f==='to'){await p.drag(200,h-60,200,h-90);await p.drag(5,h-20,5,h-80);const b=await S();p.ok(b.n>=0&&b.v==='guang',`${z} ${h}: dragging does not lose the search`);await p.keyboard.press('Escape');p.ok(/Canton/.test(await p.inputValue('#to')),`${z} ${h}: Escape restores`)}
    await p.context().close()}})().catch(E),
  (async()=>{for(const [w,h,z] of [[375,667,'l'],[375,560,'s'],[667,375,'s'],[390,740,'l']]){const p=await open(t,{ls:{'lin-text':z},opt:{viewport:{width:w,height:h}}});await p.trip('GZ:广州南站','GZ:广州塔');await p.click('#to');await p.keyboard.type('guang');await p.waitForTimeout(120);
    p.ok(await p.evaluate(()=>{const q=document.querySelector('.sug');q.scrollTop=9e6;const r=[...q.querySelectorAll('[data-i]')].pop().getBoundingClientRect(),e=document.elementFromPoint(r.x+r.width/2,r.bottom-6);return !!e&&q.contains(e)}),`${w}x${h} ${z}: the last result is clear of the bar`);await p.context().close()}})().catch(E),
  (async()=>{const p=await open(t);await hands(p);await p.trip('GZ:广州南站','GZ:广州塔');
    const tap2=async(x,y)=>{await p.touchscreen.tap(x,y);await p.waitForTimeout(60);await p.touchscreen.tap(x,y);await p.waitForTimeout(150)};const s=await p.see(),y=(s.a+s.b)/2;let v=await p.vb();let n;for(let k=0;k<3;k++){await tap2(200,y);n=await p.vb();if(n[2]!==v[2])break;await p.waitForTimeout(500);await p.keyboard.press('Escape')}   // the two taps can come too far apart on a busy computer
    p.ok(Math.abs(n[2]/v[2]-.5)<.02&&!await p.locator('.pop').count(),`double-tap zooms in on the strip ${v[2]} > ${n[2]}`);
    await p.waitForTimeout(400);await p.click('#mapfull');await p.waitForTimeout(150);v=await p.vb();await tap2(180,400);n=await p.vb();p.ok(Math.abs(n[2]/v[2]-.5)<.02,'and in full screen');p.ok(await p.evaluate(()=>document.querySelector('footer').inert),'the footer is out of reach behind the full map');await p.click('#mapx');p.ok(await p.evaluate(()=>!document.querySelector('footer').inert),'and back after');
    await p.waitForTimeout(400);p.ok(!!await p.tapStation()&&await p.locator('.pop').count()===1,'one tap still opens a station');await p.keyboard.press('Escape');await p.evaluate(()=>scrollTo(0,0));await p.waitForTimeout(400);
    v=await p.vb();await p.drag(5,220,5,120);p.ok(String(await p.vb())===String(v)&&await p.y()>40,`dragging beside the form scrolls the page, not the map ${await p.y()}`);await p.context().close()})().catch(E),
  (async()=>{for(const [w,h,z] of [[390,740,'s'],[360,640,'l']]){const p=await open(t,{ls:{'lin-text':z},opt:{viewport:{width:w,height:h}}});await p.evaluate(()=>document.body.insertAdjacentHTML('beforeend','<div class="updbar" id="u9">New version<button class="btn">Update</button></div>'));p.ok(await p.evaluate(()=>{const r=document.querySelector('#u9 .btn').getBoundingClientRect();return document.elementFromPoint(r.x+5,r.y+5).closest('#u9')!==null}),`${w}: the update bar can be tapped`);await p.click('#gear');
    p.ok(await p.evaluate(()=>[...document.querySelectorAll('#sheet button')].filter(b=>b.offsetParent).every(b=>{b.scrollIntoView({block:'nearest'});const r=b.getBoundingClientRect();return b.contains(document.elementFromPoint(r.x+r.width/2,r.y+r.height/2))})),`${w}: a waiting update never covers the settings`);await p.context().close()}})().catch(E),
  (async()=>{const p=await open(t,{ls:{'lin-favs':JSON.stringify([null,{a:1},{id:'SZ:福田',label:'Hotel'}])}});await p.trip('GZ:广州南站','GZ:广州塔');await p.focus('#to');await p.waitForTimeout(60);p.ok(/Hotel/.test(await p.locator('.sug').innerText()),'junk among the saved places is skipped');
    const A=()=>p.evaluate(()=>{const e=document.activeElement;return e.id||e.innerText.trim().split('\n')[0]||e.tagName});const seen=[];for(let i=0;i<4;i++){await p.keyboard.press('Tab');seen.push(await A())}p.ok(seen.join()==='Hotel,near,fadd,fedit',`the keyboard reaches everything in the popup: ${seen}`);for(let i=0;i<4;i++)await p.keyboard.press('Shift+Tab');p.ok(await A()==='to','and goes back to the box: '+await A());
    await p.keyboard.type('futian');await p.waitForTimeout(80);await p.keyboard.press('Enter');await p.waitForTimeout(80);p.ok(/Futian/.test(await p.inputValue('#to'))&&await p.evaluate(()=>!!document.activeElement.closest('.field.to')),'after Enter the focus stays at the field: '+await A());
    await p.focus('#to');await p.keyboard.type('zzzqqq');await p.waitForTimeout(80);await p.keyboard.press('Tab');p.ok(await p.evaluate(()=>!!document.activeElement.closest('.sug')),'the Amap and AI links can be reached');await p.context().close();
    for(const j of ['{"a":1}','"x"','7']){const q=await open(t,{ls:{'lin-favs':j}});await q.click('#to');await q.waitForTimeout(60);q.ok(await q.isVisible('#near'),'junk saved places: the popup still opens '+j);await q.context().close()}
    const e=await open(t,{ls:{'lin-easy':'1'}});await e.trip('GZ:广州南站','GZ:广州塔');p.ok=e.ok;e.ok(await e.evaluate(()=>{const d=[...document.querySelectorAll('.dots i')],b=[...document.querySelectorAll('#res .tools .btn')].map(x=>x.getBoundingClientRect()),r=document.querySelector('#res .tools').getBoundingClientRect(),acc=getComputedStyle(document.querySelector('#en')).backgroundColor;return d.length>2&&d.every(x=>x.offsetWidth>=8)&&Math.abs(b[b.length-1].right-r.right)<2&&getComputedStyle(document.querySelector('#res [data-guide]')).backgroundColor===acc}),'Easy view: progress dots, and two buttons that fill the row');await e.shot('easy');await e.context().close()})().catch(E)])};

(async()=>{B=await chromium.launch();
  await Promise.all(Object.keys(P).filter(k=>!only.length||only.includes(k)).map(k=>P[k](k).catch(e=>{errs.push(k+': '+e.message.split('\n')[0]);console.log('FAIL '+k+' stopped: '+e.message.split('\n').slice(0,4).join(' | '))})));
  console.log('ERR',errs);await B.close();process.exit(errs.length?1:0)})();
