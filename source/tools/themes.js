// The themes: choosing (t1), colours (t2), every screen (t3).
// Needs the site served from the repository root: python3 -m http.server 8765   then   node source/tools/themes.js [shots-folder] [part ...]
const {chromium,devices}=require('playwright');
const D=process.argv[2]||'/tmp',U='http://localhost:8765/index.html',only=process.argv.slice(3),errs=[],P={},K=['palace','market','porcelain','ink','cq','sz'];let B;
async function open(t,{ls={},opt={},block=false}={}){
  const c=await B.newContext({...devices['iPhone 13'],viewport:{width:390,height:740},deviceScaleFactor:1,colorScheme:'light',serviceWorkers:'block',...opt});
  await c.addInitScript(o=>{if(!localStorage.getItem('t')){localStorage.setItem('t','1');for(const k in o)localStorage.setItem(k,o[k])}},{'lin-setup':'1','lin-intro':'none','lin-inst':'1',...ls});
  if(block)await c.addInitScript(()=>{Storage.prototype.setItem=()=>{throw new Error('blocked')};Storage.prototype.getItem=()=>{throw new Error('blocked')}});
  // what the page had on <html> before its body was read
  await c.addInitScript(()=>{new MutationObserver((_,o)=>{if(document.body){window.first=document.documentElement.dataset.skin+' '+document.documentElement.dataset.pic;o.disconnect()}}).observe(document,{childList:true,subtree:true})});
  const p=await c.newPage();p.setDefaultTimeout(8000);p.on('pageerror',e=>errs.push(t+': page error '+e.message));
  p.ok=(v,m)=>{console.log((v?'ok   ':'FAIL ')+t+' '+m);if(!v)errs.push(t+' '+m)};
  p.trip=async(a,z)=>{await p.evaluate(([a,z])=>{LX.pick('from',a,true);LX.pick('to',z,true)},[a,z]);await p.waitForTimeout(120)};
  p.shot=n=>p.screenshot({path:`${D}/themes_${t}_${n}.png`});
  p.ready=()=>p.waitForFunction(()=>window.LX);await p.goto(U);await p.ready();return p}
const st=p=>p.evaluate(()=>{const h=document.documentElement,s=document.getElementById('scene'),r=s?s.getBoundingClientRect():{height:0},cs=getComputedStyle(h),m=document.querySelector('main').getBoundingClientRect(),hd=document.querySelector('header'),rgb=c=>{const e=document.createElement('i');e.style.color=c;document.body.append(e);const v=getComputedStyle(e).color;e.remove();return v};
  return {skin:h.dataset.skin,pic:h.dataset.pic,h:r.height,svg:s?s.innerHTML.length:0,key:s?s.innerHTML.slice(0,900):'',main:m.top,bar:rgb(document.querySelector('meta[name=theme-color]').content)===getComputedStyle(hd).backgroundColor,head:getComputedStyle(hd).backgroundColor,page:getComputedStyle(document.body).backgroundColor,first:window.first,row:!!document.querySelector('#sheet .setpic')&&getComputedStyle(document.querySelector('#sheet .setpic')).display!=='none'}});
const choose=(p,k)=>p.click(`#sheet [data-set=skin][data-v=${k}]`);

P.t1=async t=>{
  let p=await open(t),s=await st(p);const s0=s;p.ok(s.skin==='now'&&s.h===0&&!s.svg&&s.head==='rgb(17, 20, 25)','nothing changes until one is chosen: '+JSON.stringify([s.skin,s.h,s.head]));
  await p.click('#gear');p.ok(await p.locator('#sheet [data-set=skin]').count()===7&&!(await st(p)).row,'Original and six themes in the settings; no picture switch with Original');
  const heads=new Set(),pages=new Set(),keys=new Set();
  for(const k of K){await choose(p,k);s=await st(p);heads.add(s.head);pages.add(s.page);keys.add(s.key);p.ok(s.skin===k&&s.h>=90&&s.svg>1500&&s.svg<26000&&s.bar&&s.row&&await p.evaluate(k=>localStorage.getItem('lin-skin')===k&&document.querySelectorAll('#sheet [data-set=skin][aria-pressed=true]').length===1,k),`${k} applies at once, with its picture (${s.svg}) and the phone's bar in its colour`)}
  p.ok(pages.size===6&&keys.size===6&&heads.size===6,'all different');p.ok(await p.evaluate(()=>/17, 20, 25/.test(getComputedStyle(document.querySelector('#sheet [data-v=now] .sw')).backgroundImage)),'the colours shown for Original stay its own');
  await p.click('#sheet [data-set=pic][data-v=off]');s=await st(p);p.ok(s.h===0&&s.pic==='off'&&s.main===s0.main&&s.skin==='sz','the picture can be turned off, the colours stay, the space comes back');
  await p.reload();await p.ready();s=await st(p);p.ok(s.first==='sz off'&&s.h===0&&s.page!==s0.page,'both are remembered, before the first paint');
  await p.click('#gear');await p.click('#sheet [data-set=pic][data-v=on]');p.ok((await st(p)).h>=90,'and on again');await choose(p,'now');s=await st(p);
  p.ok(s.h===0&&s.page===s0.page&&s.head===s0.head&&s.bar&&!s.row,'Original brings the old look back');await p.context().close();
  p=await open(t,{ls:{'lin-skin':'zzz','lin-pic':'{'}});s=await st(p);p.ok(s.skin==='now'&&s.pic==='on'&&s.page===s0.page,'junk in storage is ignored');await p.context().close();
  p=await open(t,{block:true});if(await p.locator('#setup .su').count())await p.click('#sugo').catch(()=>{});await p.evaluate(()=>delete document.documentElement.dataset.setup);await p.click('#gear');await choose(p,'ink');p.ok((await st(p)).skin==='ink','storage blocked: still changes');await p.context().close();
  // the phone turns dark while the app is open
  p=await open(t,{ls:{'lin-skin':'market'}});const a=await st(p);await p.emulateMedia({colorScheme:'dark'});await p.waitForTimeout(80);s=await st(p);p.ok(s.page!==a.page&&s.bar,'follows the phone into the dark');await p.click('#gear');await p.click('#sheet [data-th=light]');p.ok((await st(p)).page===a.page,'Light chosen wins over a dark phone');await p.context().close();
};
P.t2=async t=>{
  const p=await open(t);await p.trip('GZ:体育西路','HK:銅鑼灣');
  const look=()=>p.evaluate(()=>{const cs=getComputedStyle(document.documentElement),v=n=>cs.getPropertyValue('--'+n).trim(),e=document.createElement('i');document.body.append(e);const lum=n=>{e.style.color=`var(--${n})`;const c=getComputedStyle(e).color.match(/[\d.]+/g).slice(0,3).map(x=>x/255).map(x=>x<=.03928?x/12.92:((x+.055)/1.055)**2.4);return .2126*c[0]+.7152*c[1]+.0722*c[2]},cr=(a,b)=>{const [x,y]=[lum(a),lum(b)].sort((p,q)=>q-p);return (x+.05)/(y+.05)};
    const bad=[];for(const x of 'ink/page ink/card ink/soft mute/page mute/card mute/soft link/page link/card link/soft acci/acc tinti/tint picki/pick signi/sign signm/sign field/sign signi/sign2 signm/sign2 platei/plate headi/head headm/head warn/card warn/page good/card'.split(' ')){const [a,b]=x.split('/'),r=cr(a,b);if(r<(/^(warn|good)/.test(x)?4:4.5))bad.push(x+' '+r.toFixed(2))}
    if(cr('acc','card')<3)bad.push('acc/card');if(lum('sign')>.03)bad.push('boards not dark');const own=['halo','ink','card','page','acc'].map(n=>{e.style.color=`var(--${n})`;return getComputedStyle(e).color});e.remove();   // the exit's badge and the outline of the route are the theme's
    return {bad,lines:[...document.querySelectorAll('#res .no')].slice(0,-1).map(b=>getComputedStyle(b).backgroundColor).concat([...document.querySelectorAll('g#route path,g#route polyline')].map(b=>getComputedStyle(b).stroke)).filter(c=>!own.includes(c)).join('|')}});
  const L={};for(const th of ['light','dark'])for(const k of ['now',...K]){await p.evaluate(([k,th])=>{const h=document.documentElement;h.dataset.skin=k;h.dataset.theme=th},[k,th]);const r=await look();if(k==='now')L[th]=r.lines;else p.ok(!r.bad.length&&r.lines===L[th]&&r.lines.length>90,`${k} ${th}: words are clear, boards dark, line colours untouched ${r.bad.join(', ')} ${r.lines===L[th]?'':r.lines.slice(0,200)+' / '+L[th].slice(0,200)}`)}
  await p.context().close();
};
P.t3=async t=>{
  await Promise.all([[390,740,{'lin-theme':'light'}],[320,568,{'lin-text':'l','lin-theme':'dark','lin-corners':'round'}],[360,640,{'lin-text':'m','lin-lang':'zh','lin-theme':'light'}],[740,390,{'lin-theme':'dark'}],[1280,800,{'lin-theme':'light'}]].map(async([w,h,ls],i)=>{const k0=K[i],p=await open(t,{ls:{...ls,'lin-skin':k0},opt:{viewport:{width:w,height:h},...(w>1000?{isMobile:false,hasTouch:false}:{})}});
    const fit=async m=>{const r=await p.evaluate(()=>({side:document.documentElement.scrollWidth<=document.documentElement.clientWidth&&innerWidth<=document.documentElement.clientWidth+17}));p.ok(r.side,`${w} ${m}: no sideways scrolling`)};
    await p.trip('GZ:体育西路','HK:銅鑼灣');
    for(const tab of ['route','lines','maps','help','rail']){await p.click('#t-'+tab);await p.waitForTimeout(80);const s=await st(p);p.ok(s.h>=(h<480?50:90)&&s.h<=130&&s.main>=s.h,`${w} ${tab}: picture above the page ${s.h}`);await fit(tab);if(tab==='route'||tab==='lines')await p.shot(w+tab)}
    await p.click('#t-route');await p.click('#gear');const g=await p.evaluate(()=>[...document.querySelectorAll('#sheet button')].filter(b=>b.offsetParent).map(b=>{const r=b.getBoundingClientRect();return [b.textContent.trim(),r.height>=44&&b.scrollWidth<=b.clientWidth+1&&r.left>=0&&r.right<=innerWidth]}).filter(x=>!x[1]));p.ok(!g.length,`${w}: the theme buttons fit ${JSON.stringify(g)}`);await p.locator('#sheet .setpic').scrollIntoViewIfNeeded();await p.shot(w+'gear');
    if(ls['lin-lang']==='zh')p.ok(!/[A-Za-z]{3}/.test(await p.innerText('#sheet .setskin')+await p.innerText('#sheet .setpic')),'the theme settings are Chinese');
    await p.click('#sheet [data-done]');await p.click('[data-guide]');await p.waitForTimeout(80);p.ok(await p.evaluate(()=>{const r=document.querySelector('.ovl').getBoundingClientRect(),e=document.elementFromPoint(innerWidth/2,90);return r.top<=0&&!!e.closest('.ovl')}),`${w}: the guide covers the picture`);await p.shot(w+'guide');await p.context().close()}));
};
(async()=>{B=await chromium.launch();await Promise.all(Object.keys(P).filter(k=>!only.length||only.includes(k)).map(k=>P[k](k).catch(e=>{errs.push(k+': '+e.message.split('\n').slice(0,3).join(' '));console.log('FAIL',k,e.message.split('\n')[0],(e.stack||'').match(/themes\.js:\d+/)?.[0])})));
console.log('ERR',JSON.stringify(errs));await B.close();process.exit(errs.length?1:0)})();
