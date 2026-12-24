// The glance-card guide (g1, g4), the city list (g2) and the smooth map (g3).
// Needs the site served from the repository root: python3 -m http.server 8765   then   node source/tools/guide.js [shots-folder] [part ...]
const {chromium,devices}=require('playwright');
const D=process.argv[2]||'/tmp',U='http://localhost:8765/index.html',only=process.argv.slice(3),errs=[],P={};let B;
async function open(t,{ls={},opt={},all=false,go=true}={}){
  const c=await B.newContext({...devices['iPhone 13'],viewport:{width:390,height:740},deviceScaleFactor:1,colorScheme:'light',serviceWorkers:'block',...opt});
  await c.addInitScript(o=>{if(!localStorage.getItem('t')){localStorage.setItem('t','1');for(const k in o)localStorage.setItem(k,o[k])}},{'lin-setup':'1','lin-news':'off','lin-intro':'none','lin-inst':'1',...ls});
  const p=await c.newPage();p.setDefaultTimeout(8000);p.on('pageerror',e=>errs.push(t+': page error '+e.message));
  p.ok=(v,m)=>{console.log((v?'ok   ':'FAIL ')+t+' '+m);if(!v)errs.push(t+' '+m)};
  p.trip=async(a,z)=>{await p.evaluate(([a,z])=>{LX.pick('from',a,true);LX.pick('to',z,true)},[a,z]);await p.waitForTimeout(120)};
  p.shot=n=>p.screenshot({path:`${D}/guide_${t}_${n}.png`});
  p.ready=()=>p.waitForFunction(()=>window.LX,null,{timeout:30000});
  if(go){await p.goto(U);await p.ready()}
  if(all){await p.evaluate(async a=>{for(const id of a===true?[...Object.keys(LX.PKX.cities),...Object.keys(LX.PKX.rail)]:a){const k=await (await fetch('packs/'+id+'.json')).json();await LX.IDB.put(k)}},all);await p.reload();await p.ready()}
  return p}
// the card in view
const card=p=>p.evaluate(()=>{const w=document.getElementById('gsw');if(!w)return null;const i=Math.round(w.scrollLeft/w.clientWidth),c=w.children[i],tb=[...document.querySelectorAll('.gtabs [data-gt]')];
  return {i,n:w.children.length,txt:c.innerText.replace(/\s+/g,' '),cur:tb.findIndex(b=>b.getAttribute('aria-current')==='step'),tabs:tb.map(b=>b.innerText.trim()||b.getAttribute('aria-label')),next:document.getElementById('gn').innerText,back:document.getElementById('gb').disabled,
    clk:(c.querySelector('.gclk')||{innerText:''}).innerText.replace(/\s+/g,' '),cls:(c.querySelector('.gclk')||{className:''}).className,
    wide:[...c.querySelectorAll('*')].filter(e=>{const r=e.getBoundingClientRect(),q=c.getBoundingClientRect();return r.width&&(r.right>q.right+.5||r.left<q.left-.5)}).length}});
const guide=async p=>{await p.click('[data-guide]');await p.waitForTimeout(80);return card(p)};
const next=async p=>{await p.click('#gn');await p.waitForTimeout(450);return card(p)};

P.g1=async t=>{
  let p=await open(t);await p.trip('GZ:体育西路','HK:銅鑼灣');let s=await guide(p);await p.shot('ride');
  p.ok(s.n>=8&&s.tabs.length===s.n&&s.cur===0&&s.back,`a card and a tab for every part: ${s.n} ${s.tabs}`);
  p.ok(/西塱/.test(s.txt)&&/Get off at: 芳村 Fangcun/.test(s.txt)&&/Huangsha 黄沙/.test(s.txt)&&/just before yours/.test(s.txt)&&/7 more stops/.test(s.txt),'the board, where to get off, the stop before: '+s.txt.slice(0,330));
  p.ok(await p.evaluate(()=>{const c=document.querySelector('.gc'),e=[...c.querySelectorAll('*')].find(x=>/^Right train\?/.test(x.textContent)&&!x.closest('details'));if(!e)return false;const li=e.closest('li')||e,r=li.getBoundingClientRect();return /Yangji/.test(li.textContent)&&/other side/.test(li.textContent)&&r.height>20&&r.bottom<document.querySelector('.guide .enav').getBoundingClientRect().top}),'"Right train?" is on the card, seen without opening or scrolling');
  p.ok(/Then change to Line 22/.test(s.txt)&&/换乘/.test(s.txt)&&/Panyu Square/.test(s.txt)&&/Line 22/.test(s.next),'and what comes next: '+s.next);
  p.ok(await p.locator('.gc').first().locator('[data-say]').count()===1&&await p.locator('.gc').first().locator('[data-staff]').count()===1,'Read aloud and Show to staff are there');
  await p.evaluate(()=>{window.said=[];speechSynthesis.speak=u=>said.push(u.text)});s=await next(p);await p.locator('.gc').nth(1).locator('[data-say]').click();
  p.ok(s.i===1&&s.cur===1&&(await p.evaluate(()=>said)).some(x=>/Change to Line 22.*Take Line 22/.test(x)),'Next goes to the next train; its spoken words start with the change');
  const kinds=[];for(let i=0;i<20;i++){s=await card(p);kinds.push(s.txt.slice(0,40));if(s.wide||/undefined|null|NaN/.test(s.txt))p.ok(false,'card '+s.i+' '+s.txt.slice(0,90));if(s.i===s.n-1)break;await next(p)}
  p.ok(kinds.some(x=>/railway station/.test(x))&&/You have arrived/.test(s.txt)&&/Which exit/.test(s.txt)&&s.next==='Finish','to the arrival and its exits');await p.shot('exit');
  await p.click('.gtabs [data-gt="3"]');await p.waitForTimeout(700);s=await card(p);await p.shot('train');p.ok(s.i===3&&/Right train\?/.test(s.txt)&&/must|check that yours stops/.test(s.txt)&&/12306/.test(s.txt)&&!/more stops/.test(s.txt),'a train: no stops to count, the ticket says it: '+s.txt.slice(0,360));
  await p.evaluate(()=>{const w=document.getElementById('gsw');w.scrollTo({left:w.clientWidth*2,behavior:'instant'})});await p.waitForTimeout(200);s=await card(p);p.ok(s.cur===2,'swiping moves the tab too');
  await p.setViewportSize({width:740,height:390});await p.waitForTimeout(250);s=await card(p);p.ok(s.i===2&&s.cur===2,'turning the phone keeps the card');await p.setViewportSize({width:390,height:740});
  await p.click('#ox');p.ok(!await p.locator('.ovl').count(),'closes');await p.context().close();
  // rides of 1, 2 and 3 stops, a loop line, a ferry, only a walk or one ride
  p=await open(t);const L=await p.evaluate(()=>{const l=LX.LN.GZ1||LX.D.lines.find(x=>x.city==='GZ'&&!x.loop&&x.st.length>8),lo=LX.D.lines.find(x=>x.loop);return {a:l.st.slice(2,7),lo:lo&&[lo.st[0],lo.st[3]]}});
  for(const k of [1,2,3,4]){await p.trip(L.a[0],L.a[k]);s=await guide(p);p.ok(s.n===2&&/Right train\?|next stop/.test(s.txt)&&(k===1?/very next stop/.test(s.txt):/just before yours/.test(s.txt))&&(k===4?/1 more stop\b/.test(s.txt):!/more stop/.test(s.txt))&&!/undefined/.test(s.txt),`${k} stops: ${s.txt.slice(0,300)}`);await p.click('#ox')}
  if(L.lo){await p.trip(...L.lo);s=await guide(p);p.ok(/circle|内|外/.test(s.txt)&&!/undefined/.test(s.txt),'a loop line: '+s.txt.slice(0,160));await p.shot('loop');await p.click('#ox')}
  await p.trip('SZ:海上世界','MO:媽閣');s=await guide(p);for(let i=0;i<12&&!/ferry at/i.test(s.txt);i++)s=await next(p);await p.shot('ferry');p.ok(/Get off the ferry at/.test(s.txt)&&!/12306/.test(s.txt),'a ferry: '+s.txt.slice(0,240));await p.click('#ox');await p.context().close();
  // the clock
  p=await open(t,{go:false});await p.clock.install({time:new Date('2027-01-05T23:50:00')});await p.goto(U);await p.ready();
  const tr=async(a,z)=>{await p.evaluate(([a,z])=>{LX.pick('from',a,true);LX.pick('to',z,true)},[a,z]);await p.clock.runFor(300)},op=async()=>{await p.click('[data-guide]');await p.clock.runFor(700);return card(p)};
  await tr('GZ:体育西路','HK:銅鑼灣');s=await op();p.ok(/About 21 min on board/.test(s.clk)&&/when it leaves/.test(s.clk),'before: the ride time and the offer: '+s.clk);
  await p.click('.gclk button');await p.clock.runFor(600);s=await card(p);p.ok(/About 21 min left/.test(s.clk)&&/about 00:10 next day/.test(s.clk),'one tap starts it, over midnight: '+s.clk);await p.shot('clock');
  await p.clock.runFor(5*60000);s=await card(p);p.ok(/About 16 min left/.test(s.clk)&&/near /.test(s.clk),'it counts by itself: '+s.clk);
  await p.click('#ox');await p.reload();await p.ready();await p.clock.runFor(300);s=await op();p.ok(s.i===0&&/About 1[56] min left/.test(s.clk),'closing the app does not lose it: '+s.clk);
  await p.clock.runFor(14*60000);s=await card(p);p.ok(/Get ready/.test(s.clk)&&/soon/.test(s.cls),'Get ready near the end: '+s.clk);await p.shot('ready');
  await p.clock.runFor(2*60000);s=await card(p);p.ok(/Get off about now/.test(s.clk)&&/芳村/.test(s.clk)&&/now/.test(s.cls),'then Get off about now: '+s.clk);
  await p.click('#gn');await p.clock.runFor(700);await p.click('.gc:nth-child(2) .gclk button');await p.clock.runFor(700);await p.click('#ox');s=await op();p.ok(s.i===1&&/left/.test(s.clk),'the guide opens again on the train whose clock runs: '+s.i);
  await p.click('.gc:nth-child(2) [data-stop]');await p.clock.runFor(700);s=await card(p);p.ok(/on board/.test(s.clk),'it can be stopped');await p.click('.gc:nth-child(2) .gclk button');await p.click('#ox');
  await tr('SZ:福田','SZ:机场');s=await op();p.ok(s.i===0&&/on board/.test(s.clk),'another trip has its own clock: '+s.clk);await p.click('#ox');
  await p.clock.runFor(4*3600000);await tr('GZ:体育西路','HK:銅鑼灣');s=await op();p.ok(s.i===0&&/on board/.test(s.clk),'an old clock is forgotten');await p.context().close();
  // storage blocked; Large text on a small phone; Chinese; dark
  p=await open(t,{go:false});await p.addInitScript(()=>{const no=()=>{throw new Error('blocked')};Storage.prototype.setItem=no});await p.goto(U);await p.ready();if(await p.locator('#sugo').count()){await p.click('#sugo');await p.waitForTimeout(300)}
  await p.trip('GZ:体育西路','GZ:广州塔');s=await guide(p);await p.click('.gclk button');await p.waitForTimeout(600);s=await card(p);p.ok(/left|ready/i.test(s.clk),'storage blocked: the clock still runs: '+s.clk);await p.context().close();
  for(const [w,h,ls] of [[320,568,{'lin-text':'l'}],[360,640,{'lin-text':'l','lin-theme':'dark','lin-corners':'round','lin-lang':'zh'}],[390,740,{'lin-lang':'zh'}]]){p=await open(t,{ls,opt:{viewport:{width:w,height:h}}});await p.trip('GZ:体育西路','HK:銅鑼灣');s=await guide(p);let bad=s.wide,en=0;await p.shot('w'+w+(ls['lin-lang']||''));
    await p.click('.gclk button');await p.waitForTimeout(600);for(let i=0;i<20;i++){s=await card(p);bad+=s.wide;if(ls['lin-lang']&&/\b(Get|Then|About|Follow|Stop|Right|stops?)\b/.test(s.txt+s.next)){en++;console.log(s.txt.slice(0,300))}if(s.i===s.n-1)break;await next(p)}
    p.ok(!bad&&!en&&s.i===s.n-1,`${w} ${JSON.stringify(ls)}: every card fits ${bad} ${en}`);await p.context().close()}
};

P.g2=async t=>{
  const some=['BJ','SH','NJ','SUZ','HGH','CQ'];let p=await open(t,{all:some});await p.click('#t-maps');await p.waitForTimeout(400);
  const btn='#omsel .cbtn',pop='#cpop',txt=()=>p.evaluate(()=>document.getElementById('cpop').innerText.replace(/\s+/g,' ')),name=h=>p.locator(h+' .cbtn').innerText(),img=()=>p.evaluate(()=>LX.OM.find(m=>[m[2],m[4]].includes(document.getElementById('oimg').getAttribute('src')))?.[0]);
  p.ok(/Guangzhou 广州/.test(await name('#omsel'))&&!await p.locator(pop).count()&&!await p.locator('#omsel .cpin button').count(),'one button with the city; no pins at first');
  await p.click(btn);await p.waitForTimeout(100);await p.shot('list');let x=await txt();p.ok(/All cities.*Beijing.*Chongqing.*Dongguan.*Suzhou/.test(x)&&!/Pinned|Recent/.test(x),'all cities, A to Z: '+x.slice(0,160));
  p.ok(await p.evaluate(()=>{const r=document.getElementById('cpop').getBoundingClientRect(),n=document.querySelector('nav').getBoundingClientRect(),b=document.querySelector('#omsel .cbtn').getBoundingClientRect();return r.top>=b.bottom-1&&r.bottom<=n.top&&r.left>=0&&r.right<=innerWidth&&document.activeElement.id!=='cq'}),'under the button, above the bar, no keyboard yet');
  for(const [q,w,no] of [['suz','SUZ','BJ'],['苏州','SUZ','BJ'],['jiangsu','NJ','BJ'],['澳门','MO','GZ'],['guangdong','SZ','BJ'],["shang hai",'SH','BJ']]){await p.fill('#cq',q);p.ok(await p.locator(`${pop} [data-cgo=${w}]`).count()===1&&!await p.locator(`${pop} [data-cgo=${no}]`).count(),`search ${q} finds ${w}`)}
  await p.fill('#cq','chengdu');p.ok(await p.locator(`${pop} [data-cget=CD]`).count()===1,'a city that is not downloaded is offered');await p.click(`${pop} [data-cget=CD]`);await p.waitForTimeout(150);p.ok(/Chengdu/.test(await p.innerText('#ovl'))&&!await p.locator(pop).count(),'and opens its download');await p.click('#ox');
  await p.click(btn);await p.fill('#cq','zzzz');p.ok(/No city called/.test(await txt()),'nothing found says so');await p.fill('#cq','');
  await p.click(`${pop} [data-pin=SH]`);await p.click(`${pop} [data-pin=CQ]`);x=await txt();p.ok(/Pinned Shanghai.*Chongqing.*All cities/.test(x)&&await p.isVisible(pop),'pinning keeps the list open: '+x.slice(0,120));await p.shot('pinned');
  const till=async c=>{for(let i=0;i<50&&await img()!==c;i++)await p.waitForTimeout(100)};   // the picture can take a while on a busy computer
  await p.click(`${pop} [data-cgo=BJ] >> nth=0`);await till('BJ');p.ok(!await p.locator(pop).count()&&/Beijing/.test(await name('#omsel'))&&await img()==='BJ','a city opens its map and the list closes');
  p.ok((await p.locator('#omsel .cpin button').allInnerTexts()).join().replace(/\s/g,'')==='Shanghai,Chongqing','pinned cities under the button');await p.click('#omsel .cpin [data-cgo=SH]');await till('SH');p.ok(await img()==='SH','one tap for a pinned city');
  await p.click(btn);x=await txt();p.ok(/Recent Beijing.*Guangzhou.*All cities/.test(x),'recent cities, newest first: '+x.slice(0,140));
  await p.keyboard.press('Escape');p.ok(!await p.locator(pop).count()&&await p.evaluate(()=>document.activeElement.matches('#omsel .cbtn')),'Escape closes, back on the button');
  await p.click(btn);await p.mouse.click(200,20);p.ok(!await p.locator(pop).count(),'a tap outside closes');await p.click(btn);await p.click(btn);p.ok(!await p.locator(pop).count(),'so does the button');
  await p.click(btn);await p.click('#t-lines');await p.waitForTimeout(150);p.ok(!await p.locator(pop).count(),'and changing tab');
  // Lines: the same list, the same pins, and trains
  p.ok(await p.locator('.citysel2 .cpin [data-cgo=SH]').count()===1,'Lines has the same pins');await p.click('.citysel2 .cbtn');p.ok(/Trains/.test(await txt()),'and the trains between cities');await p.click(`${pop} [data-cgo=R]`);p.ok(await p.locator('.lcard').count()>10&&/Trains/.test(await name('.citysel2')),'which open');
  await p.click('.citysel2 .cpin [data-cgo=CQ]');p.ok((await p.locator('.lcard').first().getAttribute('data-l')).startsWith('CQ'),'a pinned city lists its lines');
  await p.reload();await p.ready();await p.click('#t-lines');p.ok(/Chongqing/.test(await name('.citysel2')),'opens on the last city looked at');await p.click('#t-maps');await p.waitForTimeout(400);p.ok(await img()==='SH'&&/Shanghai/.test(await name('#omsel')),'Maps too, with its own');
  await p.click('#t-route');await p.trip('BJ:'+await p.evaluate(()=>Object.keys(LX.ST).find(k=>k.startsWith('BJ:')).slice(3),0),'GZ:广州塔');await p.click('#t-maps');await p.waitForTimeout(500);p.ok(await img()==='BJ','a new trip moves it to the city of the start');await p.click('#t-lines');p.ok(/Beijing/.test(await name('.citysel2')),'Lines too');
  // the route map, full screen
  await p.click('#t-route');await p.trip('GZ:广州南站','GZ:广州塔');await p.click('#mapfull');await p.waitForTimeout(200);const vb=()=>p.$eval('#map',e=>e.getAttribute('viewBox'));const v0=await vb();await p.click('.citysel .cbtn');await p.waitForTimeout(80);await p.shot('full');
  p.ok(await p.evaluate(()=>{const r=document.getElementById('cpop').getBoundingClientRect(),e=document.querySelector('#cpop [data-cgo=SZ]');e.scrollIntoView({block:'center'});const q=e.getBoundingClientRect();return r.bottom<=innerHeight&&r.right<=innerWidth&&!!document.elementFromPoint(q.left+20,q.top+20).closest('[data-cgo=SZ]')}),'the list sits over the full-screen map');
  await p.click(`${pop} [data-cgo=SZ]`);await p.waitForTimeout(100);p.ok(await vb()!==v0&&!await p.locator(pop).count(),'and moves the map');await p.click('.citysel .cbtn');await p.keyboard.press('Escape');p.ok(await p.evaluate(()=>document.documentElement.classList.contains('mapfull'))&&!await p.locator(pop).count(),'Escape closes the list first, not the map');await p.click('#mapx');
  // a pinned city that was removed, junk in storage
  await p.evaluate(()=>{localStorage.setItem('lin-pins','["XX","GZ",5,"NN"]');localStorage.setItem('lin-cities','{"a":1}');localStorage.setItem('lin-city','{"m":"XX","l":7}')});await p.reload();await p.ready();await p.click('#t-maps');await p.waitForTimeout(300);await p.click(btn);p.ok(/Pinned Guangzhou/.test(await txt()),'removed cities and junk do no harm');await p.context().close();
  // large text, small phone, Chinese, keyboard up
  for(const [w,h,ls] of [[320,568,{'lin-text':'l'}],[390,740,{'lin-lang':'zh','lin-theme':'dark','lin-corners':'round'}]]){p=await open(t,{ls,opt:{viewport:{width:w,height:h}}});for(const [tab,h0] of [['maps','#omsel'],['lines','.citysel2']]){await p.click('#t-'+tab);await p.waitForTimeout(200);await p.click(h0+' .cbtn');await p.waitForTimeout(100);await p.shot(tab+w);
      const r=await p.evaluate(()=>{const c=document.getElementById('cpop'),r=c.getBoundingClientRect(),n=document.querySelector('nav').getBoundingClientRect();const W=document.documentElement.clientWidth;return {in:r.left>=8&&r.right<=W-8&&r.bottom<=n.top+1&&r.height>180,small:[...c.querySelectorAll('button')].filter(b=>b.getBoundingClientRect().height<43.5||b.getBoundingClientRect().width<43.5).length,en:/\b(Pinned|All cities|lines?|Change)\b/.test(c.innerText+c.querySelector('input').placeholder),page:document.documentElement.scrollWidth<=W&&innerWidth<=W+1}});p.ok(r.in&&!r.small&&r.page&&(!ls['lin-lang']||!r.en),`${w} ${tab} ${JSON.stringify(r)}`);await p.click(h0+' .cbtn')}await p.context().close()}
};

P.g3=async t=>{
  const st=p=>p.evaluate(()=>{const m=document.getElementById('map'),[x,y,w,h]=m.getAttribute('viewBox').split(' ').map(Number),px=w/m.clientWidth,on=e=>e.checkVisibility(),o={lab:[],miss:0,extra:0,size:0};
    for(const e of document.querySelectorAll('#net .stn')){const a=+e.getAttribute('cx'),b=+e.getAttribute('cy'),q=a>x&&a<x+w&&b>y&&b<y+h,far=m.classList.contains('far')&&e.classList.contains('m');if(q&&!far){if(!on(e))o.miss++;else{const r=px*(e.classList.contains('r')?4.5:e.classList.contains('big')?6:3.6);if(Math.abs(+e.getAttribute('r')/r-1)>.01)o.size++}}else if(on(e)&&(a<x-w||a>x+2*w||b<y-h||b>y+2*h))o.extra++}
    for(const e of document.querySelectorAll('#net .ln-path')){const r=e.getBBox();if(r.x<x+w&&r.x+r.width>x&&r.y<y+h&&r.y+r.height>y&&!on(e))o.miss++}
    for(const e of document.querySelectorAll('#net text.lbl'))if(on(e)&&+e.getAttribute('x')<x+w)o.lab.push(e.textContent);o.lab=o.lab.sort();return o});
  // which names fit, worked out the plain way (every name on the map, best first): the fast drawing must choose the same
  const fit=p=>p.evaluate(()=>{const m=document.getElementById('map'),[vx,vy,vw,vh]=m.getAttribute('viewBox').split(' ').map(Number),px=vw/m.clientWidth,far=m.classList.contains('far'),fs=px*12,placed=[],n=(e,a)=>+e.getAttribute(a);
    const box=(x,y,t,f)=>{let w=0;for(const ch of t)w+=ch.charCodeAt(0)>0x2e80?f:f*.56;return [x-px*2,y-f,x+w+px*2,y+f*.3]},hit=b=>placed.some(q=>b[0]<q[2]&&b[2]>q[0]&&b[1]<q[3]&&b[3]>q[1]);
    const w=document.getElementById('mapwrap').getBoundingClientRect();for(const e of document.querySelectorAll('#mapfull,#mapwrap .zoom')){const r=e.getBoundingClientRect();if(r.width)placed.push([vx+(r.left-w.left-4)*px,vy+(r.top-w.top-4)*px,vx+(r.right-w.left+4)*px,vy+(r.bottom-w.top+4)*px])}
    for(const t of m.querySelectorAll('g#route text:not(.hid)')){const b=box(n(t,'x'),n(t,'y'),t.textContent,px*13),l=(b[2]-b[0]-px*4)*({end:1,middle:.5}[t.getAttribute('text-anchor')]||0);placed.push([b[0]-l,b[1],b[2]-l,b[3]])}
    for(const c of m.querySelectorAll('g#route circle')){const x=n(c,'cx'),y=n(c,'cy'),r=n(c,'r');placed.push([x-r,y-r,x+r,y+r])}
    const C=(t,c)=>t.classList.contains(c),rank=t=>(C(t,'r')?(far?4:1):0)+(C(t,'major')?2:0),out=[];
    for(const t of [...m.querySelectorAll('#net text.lbl')].sort((a,b)=>rank(b)-rank(a))){const x=n(t,'x'),y=n(t,'y');if((far&&C(t,'m'))||x>vx+vw||y<vy||y>vy+vh+fs||x<vx-vw*.6)continue;const b=box(x,y,t.textContent,C(t,'major')?fs*1.05:fs);if(!hit(b)){placed.push(b);if(x<vx+vw)out.push(t.textContent)}}return out.sort()});
  const same=async(p,m)=>{const s=await st(p),f=await fit(p);p.ok(f.length>4&&JSON.stringify(s.lab)===JSON.stringify(f),`${m}: the same ${f.length} names as the plain way`);return s};
  let p=await open(t,{all:['SH']});for(const [a,z,n] of [['GZ:广州南站','GZ:广州塔',0],['GZ:体育西路','HK:銅鑼灣',0],['GZ:体育西路','HK:銅鑼灣',4],['SZ:福田','SZ:机场',-3]]){await p.trip(a,z);await p.click('#mapfull');await p.waitForTimeout(80);for(let i=0;i<Math.abs(n);i++)await p.click(n>0?'#zout':'#zin');
    const s=await same(p,`${a} ${z} ${n}`);p.ok(!s.miss&&!s.extra&&!s.size,`what is on the screen is drawn, the rest is not ${s.miss} ${s.extra} ${s.size}`);await p.click('#mapx')}
  await p.context().close();
  // everything downloaded: moving the map changes little
  p=await open(t,{all:true});await p.trip('GZ:公园前','GZ:广州塔');await p.click('#mapfull');await p.waitForTimeout(300);
  await p.evaluate(()=>{window._n=0;new MutationObserver(l=>_n+=l.length).observe(document.getElementById('net'),{subtree:true,attributes:true})});
  const drag=async()=>{await p.evaluate(()=>_n=0);await p.mouse.move(200,420);await p.mouse.down();for(let i=1;i<=10;i++)await p.mouse.move(200-i*8,420-i*6);await p.mouse.up();await p.waitForTimeout(60);return p.evaluate(()=>_n/10)};
  const a=await drag(),s=await same(p,'after a drag');p.ok(a<400,`all cities, one move of the finger changes ${Math.round(a)} things (was about 39,000)`);p.ok(!s.miss&&!s.size,'and new stations appear as they come in');await p.shot('drag');
  for(let i=0;i<5;i++)await p.click('#zout');const b=await drag();p.ok(b<2500,`zoomed out: ${Math.round(b)}`);await same(p,'zoomed out');
  await p.click('#zfit');const f=await st(p);p.ok(!f.miss&&!f.size&&f.lab.length>3,'back to the whole trip');await p.setViewportSize({width:740,height:390});await p.waitForTimeout(200);const r=await st(p);p.ok(!r.miss&&!r.size,'turned sideways');await p.context().close();
};
// found by the review: advice that must not send anybody off the right train, both names, closing in any way
P.g4=async t=>{
  let p=await open(t);const open1=q=>p.evaluate(q=>{const c=document.querySelectorAll('.gc')[q].cloneNode(true);c.querySelectorAll('details').forEach(d=>d.remove());return c.textContent.replace(/\s+/g,' ')},q),shut=async()=>{await p.click('#ox')};
  const id=(l,n)=>p.evaluate(([l,n])=>LX.LN[l].st.find(i=>LX.ST[i].zh===n),[l,n]);
  await p.trip(await id('GZ18','磨碟沙'),await id('GZ18','番禺广场'));await guide(p);let x=await open1(0);await p.shot('express');
  p.ok(/Express trains skip Longtan/.test(x)&&/express train may skip/.test(x)&&!/If it is another one, get off/.test(x),'an express is not called the wrong train: '+x.slice(60,420));await shut();
  for(const [l,z] of [['HKTKLB','康城'],['HKTKL','寶琳']]){await p.trip(await id(l,'北角'),await id(l,z));await guide(p);x=await open1(0);p.ok(/Check the 往 sign/.test(x),`the branch warning is on the card to ${z}`);await shut()}
  await p.trip('GZ:花地湾','GZ:陈家祠');await guide(p);x=await open1(0);p.ok(/If it is another one, get off/.test(x)&&!/express/i.test(x),'other lines keep the plain advice');
  await p.click('[data-gt="0"]');await p.evaluate(()=>{const w=document.getElementById('gsw');w.scrollTo({left:w.clientWidth,behavior:'instant'})});await p.waitForTimeout(200);p.ok((await card(p)).cur===1,'pressing the tab of the card in view does not hold it');
  const n0=errs.length;await p.keyboard.press('Escape');await p.waitForTimeout(150);await p.setViewportSize({width:380,height:700});await p.waitForTimeout(150);p.ok(!await p.locator('.ovl').count()&&errs.length===n0,'Escape closes it without a mistake');
  // both names, whatever comes next
  let bad=[];for(const [a,z] of [['GZ:体育西路','HK:銅鑼灣'],['SZ:机场','MO:媽閣'],['GZ:公园前','MO:媽閣'],['GZ:体育西路','DG:东莞火车站']]){await p.trip(a,z);await guide(p);bad.push(...await p.evaluate(()=>[...document.querySelectorAll('.gth')].map(e=>e.innerText.replace(/\s+/g,' ')).filter(x=>/^Then (go to [^t]|walk|take|change st|change to a)/.test(x)&&!/[\u4e00-\u9fff]/.test(x))));
    bad.push(...await p.evaluate(()=>[...document.querySelectorAll('.glc .tp')].filter(e=>!e.closest('details')).map(e=>e.textContent).filter(x=>/check that yours stops at/.test(x)&&!/yours stops at [^(]*[\u4e00-\u9fff]/.test(x))));await shut()}
  p.ok(!bad.length,'stations keep both names '+bad.slice(0,3));await p.context().close();
  // notices of other rides do not push the train down
  p=await open(t,{go:false,opt:{viewport:{width:390,height:664}}});await p.clock.install({time:new Date('2026-12-24T10:00:00+08:00')});await p.goto(U);await p.ready();await p.trip('GZ:鹤边','HK:黃泥涌道');await guide(p);const o=await p.evaluate(()=>{const c=document.querySelector('.gc'),r=[...c.querySelectorAll('.gst li')].find(e=>/Right train/.test(e.textContent)).getBoundingClientRect(),n=[...c.querySelectorAll('.gapnote')];return {b:r.bottom,max:document.querySelector('.guide .enav').getBoundingClientRect().top,above:n.filter(e=>e.getBoundingClientRect().top<r.top).length,n:n.length}});await p.shot('notice');
  p.ok(o.n>0&&o.above===0&&o.b<=o.max,'the notices of other rides come after "Right train?": '+JSON.stringify(o));await p.context().close();
  p=await open(t,{ls:{'lin-lang':'zh'}});await p.trip('GZ:体育西路','HK:銅鑼灣');await guide(p);x=await open1(0);p.ok(/中间还有7站/.test(x)&&/乘车约21分钟/.test(x),'Chinese: stops in between, time on this ride');await shut();
  await p.click('#mapfull');
  for(const q of ['广州','佛山','廣州','guangzhou','foshan']){await p.click('.mapbar .cbtn');await p.fill('#cq',q);p.ok(await p.locator('#cpop [data-cgo=GZ]').count()===1,'the route map finds '+q);await p.keyboard.press('Escape')}
  await p.context().close();
};
(async()=>{B=await chromium.launch();await Promise.all(Object.keys(P).filter(k=>!only.length||only.includes(k)).map(k=>P[k](k).catch(e=>{errs.push(k+': '+e.message.split('\n').slice(0,3).join(' '));console.log('FAIL',k,e.message.split('\n')[0],(e.stack||'').match(/guide\.js:\d+/)?.[0])})));
console.log('ERR',JSON.stringify(errs));await B.close();process.exit(errs.length?1:0)})();
