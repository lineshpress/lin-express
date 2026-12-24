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
// a page with the first-run setup done; ls = extra saved things, opt = context options
async function open(t,{ls={},opt={},go=true}={}){
  const c=await B.newContext({...PH,viewport:{width:390,height:740},deviceScaleFactor:1,colorScheme:'light',serviceWorkers:'block',...opt});
  await c.addInitScript(o=>{if(!sessionStorage.getItem('t')){sessionStorage.setItem('t','1');for(const k in o)localStorage.setItem(k,o[k])}},{'lin-setup':'1','lin-intro':'none',...ls});
  const p=await c.newPage();p.on('pageerror',e=>errs.push(t+': page error '+e.message));
  p.ok=(v,m)=>{console.log((v?'ok   ':'FAIL ')+t+' '+m);if(!v)errs.push(t+' '+m)};
  p.trip=async(a,z)=>{await p.evaluate(([a,z])=>{LX.pick('from',a,true);LX.pick('to',z,true)},[a,z]);await p.waitForTimeout(120)};
  p.shot=n=>p.screenshot({path:`${D}/sign_${t}_${n}.png`});
  if(go){await p.goto(U);await p.waitForFunction(()=>window.LX)}
  return p}

P.t1=async t=>{
  const favs=[{id:'SZ:福田',label:'Hotel'},{id:'GZ:公园前',label:'Work'}],recent=[['GZ:体育西路','SZ:机场'],['GZ:公园前','GZ:广州塔'],['SZ:福田','GZ:广州塔']];
  let p=await open(t,{ls:{'lin-look':'calm','lin-favs':JSON.stringify(favs),'gzsz-metro':JSON.stringify({from:'GZ:广州南站',to:'GZ:广州塔',mode:'few',recent})}});
  const s=await p.evaluate(()=>({f:JSON.parse(localStorage.getItem('lin-favs')),g:JSON.parse(localStorage.getItem('gzsz-metro')),look:localStorage.getItem('lin-look'),d:{...document.documentElement.dataset}}));
  p.ok(s.f.length===2&&s.f[0].label==='Hotel','update keeps saved places');
  p.ok(s.g.recent.length>=3&&s.g.recent.some(r=>r[1]==='SZ:机场')&&s.g.mode==='few','update keeps recents and Fewer changes');
  p.ok(s.look===null&&!s.d.look,'old look setting is gone');
  p.ok(s.d.text==='s'&&s.d.corners==='crisp'&&s.d.map==='behind'&&s.d.line==='side','defaults: small, square, behind, beside');
  await p.evaluate(()=>LX.setSet&&LX.setSet('corners','round'));await p.reload();await p.waitForFunction(()=>window.LX);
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
  await p.click('#sheet [data-th=dark]');p.ok(await p.evaluate(()=>getComputedStyle(document.body).backgroundColor==='rgb(12, 14, 17)'&&localStorage.getItem('lin-theme')==='dark'),'Dark applies');await p.shot('sheet_dark');await p.click('#sheet [data-th=auto]');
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
  await p.click('#way');p.ok(/Fewer changes/.test(await p.locator('#way').innerText()),'one tap changes to Fewer changes');await p.reload();await p.waitForFunction(()=>window.LX);p.ok(/Fewer changes/.test(await p.locator('#way').innerText()),'Fewer changes is remembered');
  await p.context().close();
  // long names wrap instead of being cut, and nothing is wider than the screen
  for(const x of ['s','l']){p=await open(t,{ls:{'lin-text':x},opt:{viewport:{width:360,height:640}}});const id=await p.evaluate(()=>Object.values(LX.ST).filter(s=>!s.hide).sort((a,b)=>(b.en+b.zh+b.zh).length-(a.en+a.zh+a.zh).length)[0].id);await p.trip(id,'GZ:公园前');
   const w=await p.evaluate(()=>{const n=document.querySelector('.field.from .nm');return n.scrollWidth<=n.clientWidth+1&&n.scrollHeight<=n.clientHeight+2&&document.documentElement.scrollWidth<=360});p.ok(w,'the longest station name fits at 360, '+x+': '+id);if(x==='l')await p.shot('long');await p.context().close()}};

(async()=>{B=await chromium.launch();
  await Promise.all(Object.keys(P).filter(k=>!only.length||only.includes(k)).map(k=>P[k](k).catch(e=>{errs.push(k+': '+e.message.split('\n')[0]);console.log('FAIL '+k+' stopped: '+e.message.split('\n').slice(0,4).join(' | '))})));
  console.log('ERR',errs);await B.close();process.exit(errs.length?1:0)})();
