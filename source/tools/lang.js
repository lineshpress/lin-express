// The app in Chinese: the switch (l1), a whole trip (l2), every screen with no English left (l3), odd cases (l4).
// Needs the site served from the repository root: python3 -m http.server 8765   then
//   node source/tools/lang.js [shots-folder] [part ...]
const {chromium,devices}=require('playwright');
const D=process.argv[2]||'/tmp',U='http://localhost:8765/index.html',only=process.argv.slice(3),errs=[],PH=devices['iPhone 13'];let B;const P={};
async function open(t,{ls={},opt={},hash='',setup=false}={}){
  const c=await B.newContext({...PH,viewport:{width:390,height:740},deviceScaleFactor:1,colorScheme:'light',serviceWorkers:'block',locale:'en-US',...opt});
  await c.addInitScript(o=>{if(!sessionStorage.getItem('t')){sessionStorage.setItem('t','1');for(const k in o)localStorage.setItem(k,o[k])}},{...(setup?{}:{'lin-setup':'1'}),'lin-intro':'none',...ls});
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
(async()=>{B=await chromium.launch();await Promise.all(Object.keys(P).filter(k=>!only.length||only.includes(k)).map(k=>P[k](k).catch(e=>errs.push(k+': '+e.message.split('\n')[0]))));await B.close();console.log('ERR',JSON.stringify(errs));process.exit(errs.length?1:0)})();
