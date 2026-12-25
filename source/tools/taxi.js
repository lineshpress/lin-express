// The DiDi tip (a taxi in Hong Kong and Macau): two stations close together that the train only joins by a long way round. The rule (r), the line and its popup (p), the map (m),
// other sizes and map places (s), trips with stops (w), Easy view, places and Chinese (e), Back on Android and a redraw while it is open (b).
// Needs the site served from the repository root: python3 -m http.server 8765   then   node source/tools/taxi.js [shots-folder] [part ...]
const {chromium}=require('playwright');
const D=process.argv[2]||'/tmp',U='http://localhost:8765/index.html',only=process.argv.slice(3),errs=[],P={};let B;
const UA='Mozilla/5.0 (Linux; Android 16; K) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/143.0.0.0 Mobile Safari/537.36';
let busy=0;const queue=[],turn=async f=>{if(busy>=4)await new Promise(r=>queue.push(r));else busy++;try{return await f()}finally{const n=queue.shift();if(n)n();else busy--}};
const CP='R:常平',CE='R:常平东',TX='GZ:体育西路',CT='GZ:广州塔';
async function open(t,{ls={},opt={},places,at}={}){
  const c=await B.newContext({userAgent:UA,viewport:{width:412,height:891},isMobile:true,hasTouch:true,colorScheme:'light',serviceWorkers:'block',permissions:['clipboard-read','clipboard-write'],...opt});
  await c.addInitScript(o=>{for(const k in o)localStorage.setItem(k,o[k])},{'lin-setup':'1','lin-news':'off','lin-intro':'none','lin-insthide':'1',...ls});
  await c.addInitScript(()=>addEventListener('keydown',e=>{if(window.hide)e.stopImmediatePropagation()},true));
  if(at)await c.clock.install({time:new Date(at)});
  const p=await c.newPage();p.setDefaultTimeout(6000);p.on('pageerror',e=>errs.push(t+': page error '+e.message));
  p.ok=(v,m)=>{console.log((v?'ok   ':'FAIL ')+t+' '+m);if(!v)errs.push(t+' '+m)};p.is=(a,b,m)=>p.ok(a===b,m+(a===b?'':`: “${a}”, not “${b}”`));
  p.w=(n=120)=>p.waitForTimeout(n);p.shot=n=>p.screenshot({path:`${D}/taxi_${t}_${n}.png`});
  p.txt=q=>p.evaluate(q=>{const e=document.querySelector(q);return e?e.innerText.replace(/\s+/g,' ').trim():''},q);
  p.n=q=>p.evaluate(q=>document.querySelectorAll(q).length,q);
  p.see=q=>p.evaluate(q=>{const e=document.querySelector(q);return !!e&&e.getBoundingClientRect().height>0&&getComputedStyle(e).visibility!=='hidden'},q);
  p.set=(...ids)=>p.evaluate(ids=>LX.places(ids),ids).then(()=>p.w());
  p.tapq=async q=>{const b=await p.evaluate(q=>{const e=document.querySelector(q),r0=e.getBoundingClientRect();if(r0.top<70||r0.bottom>innerHeight-90)e.scrollIntoView({block:'center'});const r=e.getBoundingClientRect();return [r.x+r.width/2,r.y+r.height/2]},q);await p.mouse.click(...b);await p.w()};
  p.back=async()=>{await p.evaluate(()=>{window.hide=true});await p.keyboard.press('Escape');await p.w(60);await p.evaluate(()=>{window.hide=false})};
  p.vb=()=>p.evaluate(()=>{const v=document.getElementById('map').viewBox.baseVal;return [v.x,v.y,v.width,v.height].map(n=>Math.round(n*100)/100).join(' ')});p.vw=()=>p.evaluate(()=>document.getElementById('map').viewBox.baseVal.width);
  // where everything is while the popup is open. The dashed line and the two ends must be in the part of the map that you see
  p.geo=()=>p.evaluate(()=>{const R=q=>{const e=document.querySelector(q);if(!e)return null;const r=e.getBoundingClientRect();return {l:r.left,t:r.top,r:r.right,b:r.bottom,w:r.width,h:r.height}},x=document.querySelector('.txp');
    return {w:innerWidth,h:innerHeight,p:R('.txp'),nav:R('nav'),bar:document.querySelector('header .top').getBoundingClientRect().bottom,tip:R('#map .tipl'),map:R('#mapwrap'),res:R('#res'),line:R('.tb'),scroll:x&&x.scrollHeight>x.clientHeight+1,over:document.documentElement.scrollWidth>innerWidth,y:scrollY,mp:document.querySelector('.plan').dataset.mp}});
  await turn(async()=>{await p.goto(U);await p.waitForFunction(()=>window.LX,null,{timeout:30000})});if(places)await p.set(...places);return p}
const shut=p=>p.context().close(),all=L=>Promise.all(L.map(f=>f()));

P.r=async t=>{const p=await open(t),f=(a,b)=>p.evaluate(([a,b])=>{const l=LX.trips(a,b,0),x=LX.taxiOf(a,b,l);return x&&{km:x.km,m:x.m}},[a,b]);
  p.is(JSON.stringify(await f(CP,CE)),'{"km":4,"m":20}','Changping to Changping East: 4 km, about 20 minutes');p.is(JSON.stringify(await f(CE,CP)),'{"km":4,"m":20}','and the other way');
  for(const [a,b,w] of [[TX,CT,'a short metro trip'],['SZ:深圳北站','HK:中環','over the border'],['HK:中環','MO:關閘','to Macau'],['R:中山','R:沙井西','over the Pearl River mouth'],[TX,'SZ:福田','another city, 100 km away'],['HK:中環','HK:尖沙咀','Hong Kong']])p.is(JSON.stringify(await f(a,b)),'null','no tip: '+w);
  // made-up places and trips, so that each limit is tested by itself
  const q=(a,b,ts,city=['GZ','GZ'])=>p.evaluate(([a,b,ts,city])=>{LX.ST.a_={id:'a_',ll:a,city:city[0],lines:[]};LX.ST.b_={id:'b_',ll:b,city:city[1],lines:[]};const L=ts.map(t=>({t,legs:[{line:'GZ1',idx:[0,1]}]})),x=LX.taxiOf('a_','b_',L);delete LX.ST.a_;delete LX.ST.b_;return x&&x.m},[a,b,ts,city]);
  p.is(await q([20.25,110.12],[20.03,110.16],[169]),null,'no tip over the sea to Hainan, only a ferry goes there');p.is(await q([19.99,110.2],[19.95,110.3],[169]),35,'but on the island there is one');
  p.is(await q([23,113],[23,113.1],[79]),null,'10 km, by car 35 minutes, train 79: not 45 minutes quicker');p.is(await q([23,113],[23,113.1],[81]),35,'81 minutes: it is');
  p.is(await q([23,113],[23,113.4],[169]),null,'41 km, by car 85 minutes, train 169: not half the time');p.is(await q([23,113],[23,113.4],[171]),85,'171 minutes: it is');p.is(await q([23,113],[23,113.45],[400]),null,'46 km is too far for a tip');
  p.is(await q([23,113],[23,113.2],[150,60]),null,'one of the other ways is quick enough: no tip');p.is(await q([22.2,113.55],[22.21,113.55],[150],['ZH','MO']),null,'a taxi does not cross the border');
  p.is(await p.evaluate(([a,b])=>LX.taxiOf(a,b,[{t:200,legs:[{kind:'taxi',from:a,to:b,t:200}]}]),[CP,CE]),null,'no train in the trip: nothing to compare');await shut(p)};

P.p=async t=>all([
  async()=>{const p=await open(t,{places:[CP,CE]});p.is(await p.n('.tax'),1,'one line');p.is(await p.txt('.tb'),'A DiDi is quicker: about 20 min Only 4 km away, but no direct train','what it says');
    p.ok(await p.evaluate(()=>{const e=document.querySelector('.tax'),o=[...document.querySelectorAll('#res>*')],i=o.indexOf(e);return o.slice(0,i).some(x=>x.matches('.ends,.strip'))&&o.slice(i).some(x=>x.matches('.tools'))&&!o.slice(0,i).some(x=>x.matches('.tools,.warnbox,.notice'))}),'under the trip, above the buttons');
    p.ok(await p.evaluate(()=>document.querySelector('.tb').getBoundingClientRect().height>=48),'big enough to tap');p.ok(!await p.see('.txp'),'the popup is closed');await p.shot('line');
    const y0=await p.evaluate(()=>scrollY),at=await p.evaluate(()=>document.querySelector('.tb').getAttribute('aria-expanded'));p.is(at,'false','the button says closed');
    await p.tapq('[data-tx]');p.ok(await p.see('.txp'),'a tap opens it');p.is(await p.evaluate(()=>document.querySelector('.tb').getAttribute('aria-expanded')),'true','the button says open');await p.shot('open');
    const s=await p.txt('.txp');p.ok(/^Why a DiDi\? The two stations are only 4 km apart, but no train runs straight between them\. You would ride about 70 km, round by Dongguan\. /.test(s),'why: '+s);
    p.ok(/DiDi about 20 min Train 2 h \d\d min, 3 changes/.test(s),'both times');p.ok(/Where to: Changping East railway station 常平东站 Copy Open DiDi 滴滴 Open Amap 高德 Taking a street taxi\? Show the driver/.test(s),'where to, and the ways to get there');p.ok(/The time by car is an estimate\. Traffic can add to it\.$/.test(s),'and that it is an estimate');
    p.is(await p.evaluate(()=>{const s=document.querySelector('.why p').textContent;return /\d km/.test(s)}),false,'a number stays with its km');
    p.is(await p.evaluate(()=>[...document.querySelectorAll('.txp a')].map(a=>decodeURIComponent(a.getAttribute('href'))).join(' ')),'diditaxi:// https://uri.amap.com/search?keyword=常平东站&city=东莞&callnative=1&src=linexpress','DiDi opens, Amap opens with the station searched');await p.tapq('[data-tcp]');p.is(await p.evaluate(()=>navigator.clipboard.readText()),'常平东站','Copy copies the name');p.ok(/paste it as the destination/.test(await p.txt('.toast')),'and says where to paste it: '+await p.txt('.toast'));p.ok(await p.see('.txp'),'the popup stays');
    p.ok(await p.evaluate(()=>document.activeElement.closest('.txp')!==null),'the screen reader is in the popup');
    await p.tapq('[data-tc]');p.ok(!await p.see('.txp'),'× closes it');p.is(await p.evaluate(()=>scrollY),y0,'the page is where it was');p.ok(await p.evaluate(()=>document.activeElement.matches('[data-tx]')),'back on the line');
    await p.tapq('[data-tx]');await p.keyboard.press('Escape');await p.w();p.ok(!await p.see('.txp'),'Escape closes it');
    await p.tapq('[data-tx]');{const g=await p.geo();await p.mouse.click(4,(g.p.t+g.p.b)/2)}await p.w();p.ok(!await p.see('.txp'),'a tap beside it closes it');
    await p.tapq('[data-tx]');await p.mouse.click(...await p.evaluate(()=>{const r=document.getElementById('t-lines').getBoundingClientRect();return [r.x+r.width/2,r.y+r.height/2]}));await p.w();p.ok(!await p.see('.txp')&&await p.see('#lines'),'another tab closes it');
    await p.tapq('#t-route');await p.set(TX,CT);p.is(await p.n('.tax'),0,'an ordinary trip has no line');p.is(await p.n('.txp'),0,'and no popup');await shut(p)},
  async()=>{const p=await open(t,{places:[CP,CE]});await p.tapq('[data-tx]');await p.tapq('.txp [data-cab]');p.ok(/请到 常平东站 Please take me to Changping East railway station\. 谢谢/.test(await p.txt('.ovl')),'the card for a street taxi: '+await p.txt('.ovl'));await p.shot('cab');
    p.ok(await p.evaluate(()=>parseFloat(getComputedStyle(document.querySelector('.ovl .zh1')).fontSize)>=40),'in big letters');await p.tapq('#ox');p.ok(!await p.see('.ovl')&&await p.see('.txp'),'closed: the popup is still there');await p.tapq('.txp [data-cab]');await p.keyboard.press('Escape');await p.w();p.ok(!await p.see('.ovl')&&await p.see('.txp'),'Escape too');await shut(p)},
  async()=>{const p=await open(t,{places:['HK:粉嶺','HK:石排']});p.ok(/^A taxi is quicker/.test(await p.txt('.tb')),'Hong Kong has taxis: '+await p.txt('.tb'));await p.tapq('[data-tx]');const s=await p.txt('.txp');p.ok(/^Why a taxi\?/.test(s)&&!/DiDi/.test(s)&&/Show the driver/.test(s),'no DiDi there: '+s);await p.shot('hk');await p.tapq('.txp [data-cab]');p.ok(/請到.*石排.*謝謝/.test(await p.txt('.ovl')),'the card in Traditional characters: '+await p.txt('.ovl'));await shut(p)},
  async()=>{const p=await open(t,{places:[CP,CE],opt:{viewport:{width:1280,height:800},isMobile:false,hasTouch:false}});await p.tapq('[data-tx]');await p.tapq('[data-tx]');p.ok(!await p.see('.txp'),'a second click on the line closes it');await shut(p)},
  async()=>{const p=await open(t,{places:[CP,CE],opt:{permissions:[]}});await p.evaluate(()=>{navigator.clipboard.writeText=()=>Promise.reject(new Error('no'))});await p.tapq('[data-tx]');await p.tapq('[data-tcp]');p.ok(/press and hold the name/.test(await p.txt('.toast')),'when copying does not work: '+await p.txt('.toast'));await shut(p)}]);

P.m=async t=>all([
  async()=>{const p=await open(t,{places:[CP,CE]}),v0=await p.vb(),w0=await p.vw();p.is(await p.n('#map .tipl'),0,'no dashed line before');p.is(await p.n('#map #route [opacity]'),0,'nothing faded');await p.tapq('[data-tx]');
    p.is(await p.n('#map .tipl'),1,'the dashed line');p.ok(await p.n('#map #route [opacity] .mc')>0&&await p.evaluate(()=>[...document.querySelectorAll('#map #route .mc')].every(e=>e.closest('[opacity]'))),'the train trip is faded');p.ok(await p.vw()<w0*.6,'the map moves closer: '+Math.round(await p.vw()/w0*100)+'%');
    const g=await p.geo();p.ok(g.tip.w>70||g.tip.h>70,'the dashed line is long enough to see: '+Math.round(Math.hypot(g.tip.w,g.tip.h))+' px');p.ok(g.tip.t>=g.bar&&g.tip.b<=Math.min(g.p.t,g.res.t+2)&&g.tip.l>=0&&g.tip.r<=g.w,'and in the open part of the map '+JSON.stringify([g.bar,g.tip.t,g.tip.b,g.p.t].map(Math.round)));
    const y=(g.tip.t+g.tip.b)/2,v1=await p.vb();await p.mouse.move(120,y);await p.mouse.down();await p.mouse.move(190,y+20,{steps:5});await p.mouse.up();await p.w();p.ok(await p.vb()!==v1,'the map can still be moved');p.ok(await p.see('.txp'),'which does not close the popup');
    await p.tapq('[data-tc]');p.is(await p.vb(),v0,'closed: the whole train trip again');p.is(await p.n('#map .tipl'),0,'without the dashed line');p.is(await p.n('#map #route [opacity]'),0,'in full colour');await shut(p)},
  async()=>{const p=await open(t,{places:[CP,CE]});await p.tapq('[data-tx]');await p.tapq('#mapfull');await p.w(200);p.ok(await p.evaluate(()=>document.documentElement.classList.contains('mapfull')),'the map on the full screen');p.is(await p.n('#map .tipl'),1,'keeps the dashed line');p.ok(!await p.see('.txp'),'without the popup on it');await p.shot('full');
    const g=await p.geo();p.ok(g.tip.t>0&&g.tip.b<g.h&&Math.hypot(g.tip.w,g.tip.h)>90,'fitted in it');await p.tapq('#mapx');await p.w(200);p.ok(await p.see('.txp'),'back: the popup is there again');const h=await p.geo();p.ok(h.p.b<=h.nav.t&&h.tip.b<=h.p.t,'in its place, the dashed line above it '+JSON.stringify([h.tip.t,h.tip.b,h.p.t,h.p.b,h.nav.t].map(Math.round)));await shut(p)},
  async()=>{const p=await open(t,{places:[CP,CE]});await p.tapq('[data-tx]');await p.evaluate(()=>LX.stationPop('R:常平'));await p.w();p.ok(await p.see('.pop'),'a station on the map can be tapped');await p.keyboard.press('Escape');await p.w();p.ok(!await p.see('.pop')&&await p.see('.txp'),'Escape closes only that');await p.keyboard.press('Escape');await p.w();p.ok(!await p.see('.txp'),'then the popup');await shut(p)}]);

P.s=async t=>all([['320',{width:320,height:640},{}],['390large',{width:390,height:740},{'lin-text':'l'}],['360small',{width:360,height:640},{'lin-text':'l'}],['412',{width:412,height:891},{}],['top',{width:412,height:891},{'lin-map':'top'}],['topl',{width:390,height:740},{'lin-map':'top','lin-text':'l'}],['end',{width:412,height:891},{'lin-map':'end'}],
  ['sideways',{width:891,height:412},{}],['sideways-s',{width:740,height:360},{'lin-text':'l'}],['tablet',{width:768,height:1024},{}],['computer',{width:1280,height:800},{}],['computer-low',{width:1280,height:620},{'lin-text':'l'}]].map(([n,v,ls])=>async()=>{const p=await open(t,{places:[CP,CE],opt:{viewport:v},ls});
    const mp=await p.evaluate(()=>document.querySelector('.plan').dataset.mp);if(mp==='top')p.ok(await p.evaluate(()=>document.querySelector('.tb').getBoundingClientRect().bottom<=document.getElementById('mapwrap').getBoundingClientRect().top),n+': the line is above the map');
    await p.tapq('[data-tx]');await p.shot(n);const g=await p.geo(),o=a=>JSON.stringify(a.map(Math.round));
    p.ok(g.p.t>=g.bar&&g.p.b<=g.nav.t&&g.p.l>=0&&g.p.r<=g.w,`${n}: the popup is between the top bar and the menu ${o([g.bar,g.p.t,g.p.b,g.nav.t])}`);p.ok(!g.over,n+': no sideways scrolling');p.ok(g.p.h>=130,n+': and high enough to read '+Math.round(g.p.h));
    if(mp==='behind'||mp==='top')p.ok(g.tip.t>=g.bar&&g.tip.b<=g.p.t,`${n}: the dashed line shows above it ${o([g.bar,g.tip.t,g.tip.b,g.p.t])}`);
    if(mp==='side')p.ok(g.tip.t>=g.bar&&g.tip.b<=g.h&&g.tip.l>=g.p.r-2,`${n}: the dashed line shows beside it ${o([g.p.r,g.tip.l])}`);
    p.ok(await p.evaluate(()=>{const e=document.querySelector('.txp');e.scrollTop=1e5;const r=document.querySelector('.txp .es').getBoundingClientRect(),q=e.getBoundingClientRect();return r.bottom<=q.bottom+1}),n+': all of it can be read');
    p.ok(await p.evaluate(()=>[...document.querySelectorAll('.txp button,.txp a,.tb')].every(e=>e.scrollWidth<=e.clientWidth+1&&e.getBoundingClientRect().height>=43)),n+': the buttons fit');
    await p.evaluate(()=>{document.querySelector('.txp').scrollTop=0});await p.tapq('[data-tc]');p.ok(!await p.see('.txp'),n+': × closes it');await shut(p)}).concat([
  async()=>{const p=await open(t,{places:[CP,CE]});await p.tapq('[data-tx]');await p.setViewportSize({width:891,height:412});await p.w(300);const g=await p.geo();p.ok(g.p.t>=g.bar-1&&g.p.b<=g.nav.t+1,'turning the phone keeps it in place '+JSON.stringify([g.bar,g.p.t,g.p.b,g.nav.t].map(Math.round)));await p.shot('turned');await shut(p)}]));

P.w=async t=>all([
  async()=>{const p=await open(t,{places:[TX,CP,CE]});p.is(await p.n('.tax'),0,'trip 1 of a plan is ordinary: no line');await p.tapq('.line [data-trip="1"]');p.is(await p.n('.tax'),1,'trip 2 has it');const v=await p.vb(),n=await p.n('#pins .pin');await p.tapq('[data-tx]');await p.shot('open');
    p.is(await p.n('#map .tipl'),1,'the dashed line');p.is(await p.n('#pins .pin'),n,'the numbers stay on the map');const g=await p.geo();p.ok(g.tip.t>=g.bar&&g.tip.b<=g.p.t&&Math.hypot(g.tip.w,g.tip.h)>70,'big enough and in view');p.ok(/Changping East/.test(await p.txt('.dr')),'to the end of this trip');
    await p.tapq('[data-tc]');p.is(await p.vb(),v,'closed: the map as before');await p.tapq('[data-all]');p.is(await p.n('.tax'),0,'none on the board');await shut(p)}]);

P.e=async t=>all([
  async()=>{const p=await open(t,{places:[CP,CE],ls:{'lin-easy':'1'}});p.is(await p.n('.tax'),1,'Easy view has it on the first card');await p.tapq('[data-tx]');const g=await p.geo();p.ok(g.p.t>=g.bar&&g.p.b<=g.nav.t,'its popup is in place');await p.shot('easy');await p.tapq('[data-tc]');await p.tapq('#en');p.is(await p.n('.tax'),0,'and not again on the next');await shut(p)},
  async()=>{const p=await open(t);const pl=await p.evaluate(([a])=>{const q=LX.PLACES.map(q=>q),st=Object.values(LX.ST).filter(s=>s.ll&&!s.hide);for(const x of q){const s=LX.ST[x.id];if(!s||!s.ll)continue;for(const y of st){if(y.kind!=='rail'||y.id===s.id||Math.abs(y.ll[0]-s.ll[0])>.3||Math.abs(y.ll[1]-s.ll[1])>.3)continue;const l=LX.trips(y.id,x.id,0);if(l.length&&LX.taxiOf(y.id,x.id,l))return {from:y.id,id:x.id,en:x.en,zh:x.zh,st:s.zh,i:q.indexOf(x)}}}return null},[CP]);
    p.ok(!!pl,'a place with a tip: '+JSON.stringify(pl));if(pl){await p.set(pl.from,TX);await p.evaluate(x=>LX.pick('to',x.id,true,LX.PLACES[x.i]),pl);await p.w();await p.tapq('[data-tx]');const s=await p.txt('.dr');p.ok(s.includes(pl.zh)&&s.includes(pl.en),'the car goes to the place itself: '+s);await p.tapq('.txp [data-cab]');p.ok((await p.txt('.ovl')).includes(pl.zh),'the card for the driver too');await p.tapq('#ox');await p.shot('place')}await shut(p)},
  async()=>{const p=await open(t,{places:[CP,CE],ls:{'lin-lang':'zh'}});p.is(await p.txt('.tb'),'打车更快：约20分钟 只有 4 公里，但没有直达车','the line in Chinese');await p.tapq('[data-tx]');const s=await p.txt('.txp');p.ok(/为什么建议打车？ 两站相距只有 4 公里，但没有直达车。坐车要绕行东莞，约 70 公里。/.test(s),'the popup in Chinese: '+s);p.ok(!/[A-Za-z]{2}/.test(s),'no English left in it');await p.shot('zh');await shut(p)},
  async()=>{const p=await open(t,{places:[CP,CE],opt:{colorScheme:'dark'}});await p.tapq('[data-tx]');await p.shot('dark');await shut(p)}]);

P.b=async t=>all([
  async()=>{const p=await open(t,{places:[CP,CE]});await p.tapq('[data-tx]');await p.back();p.ok(!await p.see('.txp')&&await p.see('.tb'),'Back closes the popup, not the app');await shut(p)},
  async()=>{const p=await open(t,{places:[CP,CE]});await p.tapq('[data-tx]');await p.tapq('#mapfull');await p.w(200);await p.back();await p.w(200);p.ok(!await p.evaluate(()=>document.documentElement.classList.contains('mapfull'))&&await p.see('.txp'),'Back leaves the full-screen map first');await p.back();p.ok(!await p.see('.txp'),'then the popup');await shut(p)},
  async()=>{const c={updated:'2026-12-25',notices:[{id:'t1',from:'2020-01-01',to:'2099-01-01',city:'DG',lines:[],stations:[],kind:'other',en:'A test notice.',zh:'测试通知。',src:'https://example.com'}]};
    const p=await open(t,{places:[CP,CE]});await p.tapq('[data-tx]');const y=await p.evaluate(()=>scrollY);await p.context().route('**/notices.json*',r=>r.fulfill({contentType:'application/json',body:JSON.stringify(c),headers:{'access-control-allow-origin':'*'}}));await p.evaluate(()=>window.dispatchEvent(new Event('online')));await p.w(500);
    p.ok(await p.n('#res .notice')>0,'news from the network redraws the trip');p.ok(await p.see('.txp'),'the open popup stays');p.is(await p.n('#map .tipl'),1,'and its line on the map');const g=await p.geo();p.ok(g.p.b<=g.nav.t&&g.tip.b<=g.p.t,'in its place');await p.tapq('[data-tc]');p.ok(!await p.see('.txp'),'and closes');await shut(p)}]);

(async()=>{B=await chromium.launch();const t0=Date.now();await Promise.all(Object.keys(P).filter(k=>!only.length||only.includes(k)).map(async k=>{try{await P[k](k)}catch(e){errs.push(k+' '+e.message.split('\n')[0]);console.log('FAIL '+k+' '+e.stack.split('\n').slice(0,3).join(' | '))}}));
  await B.close();console.log('ERR',JSON.stringify(errs),((Date.now()-t0)/1000).toFixed(0)+' s');process.exit(errs.length?1:0)})();
