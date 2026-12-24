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

(async()=>{B=await chromium.launch();
  await Promise.all(Object.keys(P).filter(k=>!only.length||only.includes(k)).map(k=>P[k](k).catch(e=>{errs.push(k+': '+e.message.split('\n')[0]);console.log('FAIL '+k+' stopped: '+e.message.split('\n').slice(0,4).join(' | '))})));
  console.log('ERR',errs);await B.close();process.exit(errs.length?1:0)})();
