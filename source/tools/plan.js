// The planner and what is around it, on the points of the review of 25 December 2026: no way out of a station and back in between two trains, no fast train
// through the night, a simpler way first when it takes about as long, rows of "Other ways to go" that can be told apart, notices of later trips on the
// board, a stop whose city was removed, the search for a famous city, storage errors.   node source/tools/plan.js [shots]   (server on 8765, repository root)
const {chromium}=require('playwright'),fs=require('fs'),path=require('path');
const SH=process.argv[2]||'/tmp',ROOT=path.join(__dirname,'../..'),ALL=fs.readdirSync(ROOT+'/packs').filter(f=>/\.json$/.test(f)).map(f=>f.slice(0,-5)),U='http://localhost:8765/index.html';
const errs=[],ok=(c,m)=>{console.log((c?'ok   ':'FAIL ')+m);if(!c)errs.push(m)};let b;
async function open({packs=[],places,ls={},opt={},init,at}={}){const c=await b.newContext({viewport:{width:412,height:891},isMobile:true,hasTouch:true,serviceWorkers:'block',timezoneId:'Asia/Shanghai',...opt});
  await c.addInitScript(o=>{if(!sessionStorage.getItem('t')){sessionStorage.setItem('t','1');for(const k in o)localStorage.setItem(k,o[k])}},{'lin-setup':'1','lin-news':'off','lin-intro':'none','lin-insthide':'1',...ls});
  if(init)await c.addInitScript(init);if(at)await c.clock.install({time:new Date(at)});
  const p=await c.newPage();p.setDefaultTimeout(9000);p.on('pageerror',e=>errs.push('page error '+e.message));await p.goto(U);await p.waitForFunction(()=>window.LX,null,{timeout:40000});
  if(packs.length){await p.evaluate(async ids=>{for(const i of ids)await LX.IDB.put(await(await fetch('packs/'+i+'.json')).json())},packs);await p.reload();await p.waitForFunction(()=>window.LX,null,{timeout:40000})}
  if(places){await p.evaluate(x=>LX.places(x),places);await p.waitForTimeout(150)}return p}
const parts={
async trains(){const p=await open({packs:ALL});
  const r=await p.evaluate(()=>{const {trips,trip,ST,LN,viaText}=LX,say=t=>Math.round(t.t)+' '+t.legs.map(l=>l.line||l.kind).join('+');
    const S='北京南 北京西 上海虹桥 广州南 深圳北 香港西九龍 杭州东 南京南 黄山北 武汉 长沙南 桂林北 南宁东 贵阳北 昆明 成都东 重庆北 西安北 洛阳龙门 大同南 兰州西 青岛 曲阜东 济南西 威海 烟台 厦门北 福州 南昌西 景德镇北 合肥南 哈尔滨西 沈阳北 三亚 珠海 汕头 天津 宜昌东 赣州西 宁波 义乌'.split(' ').map(z=>'R:'+z).filter(x=>ST[x]);
    const back=[];let n=0;
    for(const a of S)for(const z of S){if(a===z)continue;n++;const t=trip(a,z,0);if(!t)continue;t.legs.forEach((l,i)=>{if(l.link===undefined||ST[l.from].kind!=='rail')return;
      for(let j=i+1;j<t.legs.length;j++){const m=t.legs[j];if(m.line&&LN[m.line].kind==='rail')break;if(m.link!==undefined&&m.to===l.from)back.push(a+z+' '+say(t))}})}
    // rows that read the same
    let two=0,m=0;const ex=[];for(let i=0;i<S.length;i++)for(let j=0;j<S.length;j+=5){if(i===j)continue;const T=trips(S[i],S[j],0);if(T.length<2)continue;m++;const v=T.map(viaText);if(new Set(v).size<v.length){two++;if(ex.length<3)ex.push(v.join(' | '))}}
    return {n,back,two,m,ex,gz:viaText(trip('R:广州南','R:北京西',0)),jj:trips('R:青岛','R:西安北',0).map(t=>viaText(t)+' '+Math.round(t.t))}});
  ok(r.n>1200&&!r.back.length,`${r.n} trips: nobody leaves a station and comes back in between two trains (${r.back.length}) ${r.back.slice(0,2).join(' ; ')}`);
  ok(r.m>200&&!r.two,`other ways to go: every row reads differently (${r.two} of ${r.m} not) ${r.ex[0]||''}`);console.log('     '+r.gz+' ; '+r.jj.join(' ; '));
  const w=await p.evaluate(()=>{const {trip,svcWarn}=LX,f=(a,z,m)=>svcWarn(trip(a,z,0),m).join(' ').replace(/<[^>]+>/g,'');return {late:f('R:广州南','R:北京西',21*60),eve:f('R:广州南','R:北京西',18*60),day:f('R:广州南','R:北京西',8*60),near:f('R:广州南','R:长沙南',20*60),sleep:f('R:广州白云','R:海口',18*60),metro:f('GZ:体育西路','BJ:天安门东',18*60)}});
  ok(/night/.test(w.late)&&/night/.test(w.eve)&&/night/.test(w.metro),'a fast train through the night: warned '+w.late);ok(!w.day&&!w.near&&!/night/.test(w.sleep),'by day, in the evening and for the sleeper train to Hainan: no such warning '+w.day+w.near+w.sleep);
  // between two stations of a city: the words fit what is there
  const x=await p.evaluate(()=>{const o=[];for(const l of LX.D.links)if(l[3]==='xfer'){const t={t:l[2],legs:[{link:0,from:l[0],to:l[1],kind:'xfer',t:l[2],note:l[4]||''}],xf:0};o.push([l[0]+l[1],l[4]||'',LX.stepsOf(t,l[1])[0].note])}return o});
  ok(x.every(l=>l[1]),'every change of station says how: '+x.filter(l=>!l[1]).map(l=>l[0]).join(' '));
  ok(await p.evaluate(()=>LX.D.stations.filter(s=>s.kind==='rail'&&!s.lines.length&&!s.hide&&!LX.D.links.some(l=>l[0]===s.id||l[1]===s.id)).map(s=>s.zh).join(' '))==='','every railway station that can be chosen has a train');
  await p.context().close()},
async fastest(){const p=await open({packs:['CNR']}),J=JSON.parse(fs.readFileSync(ROOT+'/source/rail_times.json')).pairs;
  const r=await p.evaluate(J=>{const {trips,ST}=LX,say=t=>Math.round(t.t)+' '+t.legs.map(l=>l.line||l.kind).join('+'),far=[];
    // "Fastest" is strict: the first way has the shortest time shown, of two with the same time the one with fewer changes; and the way of "Fewer changes" is in the list
    const m0=t=>Math.round(t.t),slow=[];
    for(const k in J){const [a,z]=k.split('-').map(x=>'R:'+x);if(!ST[a]||!ST[z])continue;const T=trips(a,z,0);if(!T.length)continue;
      if(T.some(t=>m0(t)<m0(T[0])||m0(t)===m0(T[0])&&t.xf<T[0].xf))slow.push(a+z+' '+T.map(say).join(' ; '));
      const w=LX.trip(a,z,14);if(w.xf<T[0].xf&&!T.some(t=>LX.viaText(t)===LX.viaText(w)))far.push(a+z+' '+T.map(say).join(' ; '))}
    return {far,slow}},J);
  ok(!r.slow.length,`Fastest: the first way is the quickest one shown (${r.slow.length} times not) ${r.slow.slice(0,2).join(' // ')}`);
  ok(!r.far.length,`a way with fewer changes is among the others (${r.far.length} times not) ${r.far.slice(0,2).join(' // ')}`);
  const q=await p.evaluate(()=>{const T=LX.trips('GZ:体育西路','SZ:机场',0),w=T.map(t=>Math.round(t.t));return [w[0]===Math.min(...w),T.some(t=>t.xf<T[0].xf),w+'']});ok(q[0]&&q[1],'and a simpler way that takes a little longer is one of the others: '+q[2]);
  await p.context().close()},
async words(){const p=await open({packs:['CNR'],places:['R:赣州','R:赣州西']}),t=await p.innerText('#res');ok(/No metro runs/.test(t)&&!/by metro/i.test(t),'no metro there: it does not say "by metro"');
  await p.evaluate(()=>LX.places(['R:福州','R:福州南']));await p.waitForTimeout(150);await p.context().close()},
async board(){const doc={notices:[{id:'n1',from:'2026-12-24',to:'2026-12-27',city:'XA',lines:['XA2'],stations:['XA:钟楼'],kind:'closed',en:'Zhonglou station is closed until 27 December.',zh:'钟楼站封站至12月27日。',src:'https://example.org'}]};
  const P=['GZ:体育西路','CS:五一广场','XA:钟楼','GZ:广州塔'],p=await open({packs:['CNR','CS','XA'],places:P,at:'2026-12-25T09:00:00+08:00',init:`const of=window.fetch;window.fetch=(u,o)=>/notices.json/.test(String(u))?Promise.resolve(new Response(${JSON.stringify(JSON.stringify(doc))})):of(u,o)`});
  await p.waitForTimeout(500);await p.evaluate(()=>document.querySelector('[data-all]').click());await p.waitForTimeout(200);
  ok(await p.evaluate(()=>[...document.querySelectorAll('.bw')].map(r=>/Service notice/.test(r.innerText)?1:0).join(''))==='011','the board marks the trips with a service notice');await p.screenshot({path:SH+'/plan_board.png',fullPage:true});
  // the city of a stop is removed: say so, keep the plan as it was, and bring it back with the download
  await p.evaluate(()=>LX.IDB.del('XA'));await p.reload();await p.waitForFunction(()=>window.LX);await p.waitForTimeout(300);
  const via=()=>p.evaluate(()=>(JSON.parse(localStorage.getItem('gzsz-metro')).via||[]).join()),t=await p.innerText('#res');ok(/Xi’an|Xi'an/.test(t)&&/Download/.test(t),'a stop in a removed city: the trip says what is missing');await p.screenshot({path:SH+'/plan_cut.png'});
  await p.evaluate(()=>document.querySelector('.line [data-trip]')?.click());await p.waitForTimeout(150);ok(await via()==='CS:五一广场,XA:钟楼','looking at the shorter trip does not overwrite the plan: '+await via());
  await p.evaluate(async()=>LX.IDB.put(await(await fetch('packs/XA.json')).json()));await p.reload();await p.waitForFunction(()=>window.LX);await p.waitForTimeout(200);ok((await p.evaluate(()=>LX.places())).join()===P.join(),'the city is back: so is the stop');
  await p.evaluate(()=>LX.IDB.del('XA'));await p.reload();await p.waitForFunction(()=>window.LX);await p.evaluate(()=>LX.places(['GZ:体育西路','GZ:广州塔']));await p.waitForTimeout(150);ok(await via()===''&&!/Xi.an/.test(await p.innerText('#res')),'another trip: the old one is not kept in its place');await p.context().close()},
async search(){
  // only the trains are on the phone: a railway station is hidden behind its metro station, but only when that is there too (Changsha South, Beijing South: 87 of them)
  {const p=await open({packs:['CNR']});const r=await p.evaluate(()=>{const o=[];let n=0;for(const id in LX.ST){const s=LX.ST[id];if(!s.hide||!LX.PKX.cities[s.city])continue;n++;for(const q of [s.en.toLowerCase(),s.zh])if(!LX.search(q).slice(0,3).some(x=>x.id===id))o.push(q)}return {n,o,gz:LX.search('guangzhou south').filter(x=>x.id==='R:广州南').length}});
    ok(r.n>70&&!r.o.length,`trains only: every one of ${r.n} big railway stations can be chosen (${r.o.length} not) ${r.o.slice(0,6).join(', ')}`);ok(!r.gz,'where the metro is built in, its station still stands for the railway station');await p.context().close()}
  {const p=await open({packs:['CNR','CS']});const r=await p.evaluate(()=>LX.search('changsha south').map(x=>x.id));ok(!r.includes('R:长沙南')&&/^CS:/.test(r[0]),'the city is there too: its metro station stands for it, not both: '+r.slice(0,3));await p.context().close()}
  {const p=await open({packs:['BJ','JN']});const r=await p.evaluate(()=>{const f=q=>(LX.search(q)[0]||{}).id,m=(a,b)=>{const t=LX.trips(a,b,0)[0];return t?Math.round(t.t):0};return {old:['通州北关','Tongzhou Beiguan','机场南'].map(f),y:m('BJ:燕郊','BJ:红庙'),p:m('BJ:红庙','BJ:平谷')}});
    ok(r.old[0]==='BJ:运河商务区'&&r.old[1]==='BJ:运河商务区','a station with a new name is found by its old one: '+r.old);ok(Math.abs(r.y-37)<6&&Math.abs(r.p-74)<8,`Beijing Line 22: Yanjiao to Hongmiao ${r.y} min (published 37), the whole line ${r.p} (74)`);await p.context().close()}
  for(const packs of [[],['CNR']]){const p=await open({packs}),f=q=>p.evaluate(q=>{const r=LX.search(q)[0];return r?(r.pack?'pack '+r.pack+' '+r.hit:r.id):''},q),w=packs.length?' (trains downloaded)':'';
    for(const q of ["Xi'an",'Xian','西安'])ok(/^pack XA|^R:西安/.test(await f(q)),`search ${q}${w}: ${await f(q)}`);
    for(const [q,z] of [['Guilin','桂林'],['桂林','桂林'],['Huangshan','黄山'],['Qufu','曲阜']])ok((await f(q)).startsWith(packs.length?'R:'+z:'pack CNR')&&(await f(q)).includes(z),`search ${q}${w}: ${await f(q)}`);
    ok(/^pack BJ/.test(await f('Beijing')),`search Beijing${w}: ${await f('Beijing')}`);ok(await f('Canton Tower')==='GZ:广州塔','a built-in station is still first: '+await f('Canton Tower'));await p.context().close()}},
async small(){let p=await open({places:['GZ:体育西路','SZ:福田'],opt:{isMobile:false,hasTouch:false,viewport:{width:900,height:900}}});await p.focus('#from');await p.keyboard.type('gongyuan');await p.waitForTimeout(250);
  for(let i=0;i<30&&await p.evaluate(()=>!!document.activeElement.closest('.sug,.field.from'));i++)await p.keyboard.press('Tab');await p.waitForTimeout(100);ok(await p.evaluate(()=>!document.querySelector('.sug')&&document.getElementById('from').value!=='gongyuan'),'the keyboard moves on: the list closes');await p.context().close();
  for(const [n,init] of [['full',`IDBObjectStore.prototype.put=function(){throw new DOMException('full','QuotaExceededError')}`],['refused',`Object.defineProperty(window,'indexedDB',{value:{open(){throw new DOMException('no','SecurityError')}}})`]]){p=await open({init});
    await p.evaluate(()=>LX.getPacks(['XZ']).catch(()=>{}));await p.waitForTimeout(200);const t=await p.innerText('#dlbar');ok(/storage|space/i.test(t)&&!/connection/i.test(t),`storage ${n}: ${t.trim()}`);await p.context().close()}}};
(async()=>{b=await chromium.launch();const W=process.argv.slice(3);await Promise.all(Object.keys(parts).filter(k=>!W.length||W.includes(k)).map(async k=>{try{await parts[k]()}catch(e){errs.push(k+': '+e.message.slice(0,200));console.log('FAIL',k,e.message.slice(0,300))}}));await b.close();console.log('ERR',errs);process.exit(errs.length?1:0)})();
