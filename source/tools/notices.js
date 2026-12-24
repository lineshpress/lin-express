// Service notices: fetched when online, kept for offline use, shown on the routes they touch and in Help.
// Needs the site served from the repository root: python3 -m http.server 8765   then   node source/tools/notices.js [shots-folder]
const {chromium,devices}=require('playwright');const U=process.env.U||'http://localhost:8765/',D=process.argv[2]||'.';
const bad=[],ok=(c,m)=>{console.log((c?'✓ ':'✗ ')+m);if(!c)bad.push(m)};
const N=(id,o)=>Object.assign({id,from:'2027-01-05',to:'2027-01-12',city:'GZ',lines:[],stations:[],kind:'closure',en:'NOTICE-'+id.toUpperCase()+' test.',zh:'通知'+id+'。',src:'https://example.org/'+id},o);
const DOC={updated:'2027-01-07',notices:[N('a',{lines:['GZ1']}),N('b',{from:'2027-01-11',to:'2027-01-13',stations:['GZ:东山口']}),
  N('c',{city:'SZ',from:'2027-01-01',to:'2027-01-31',kind:'hours'}),N('d',{lines:['GZ1'],from:'2026-12-01',to:'2026-12-31'}),
  N('e',{lines:['GZ1'],from:'2027-01-28',to:'2027-01-30'}),N('f',{lines:['GZ3'],from:'2027-01-08',to:'2027-01-08'}),
  N('g',{city:'XA',stations:['XA:钟楼'],from:'2027-01-08',to:''}),
  // malformed entries the app must skip, not choke on
  N('m1',{lines:{GZ1:1}}),N('m2',{stations:'GZ:公园前'}),N('m3',{from:20270105}),N('m4',{en:5}),null,'x']};
const DOC2={updated:'2027-01-08',notices:[...DOC.notices,N('h',{lines:['GZ1'],from:'2027-01-08',to:'2027-01-09'})]};
const has=(t,id)=>t.includes('NOTICE-'+id.toUpperCase());
async function ctx(b,route){const c=await b.newContext({...devices['iPhone 13'],deviceScaleFactor:1,serviceWorkers:'block',timezoneId:'Asia/Shanghai'});
 await c.clock.setFixedTime(new Date('2027-01-08T10:00:00+08:00'));
 await c.addInitScript(()=>{localStorage.setItem('lin-setup','1');localStorage.setItem('lin-news','off');localStorage.setItem('lin-intro','none')});
 await c.route('**/notices.json',route);return c}
async function plan(p,a,z){for(const [f,v] of [['#from',a],['#to',z]]){await p.fill(f,v);await p.waitForTimeout(300);await p.keyboard.press('Enter');await p.waitForTimeout(300)}await p.waitForTimeout(400)}
const texts=async(p,s)=>(await p.locator(s).allInnerTexts()).join('\n');
(async()=>{const b=await chromium.launch();const errs=[];let mode='doc';
 const c=await ctx(b,r=>mode==='doc'?r.fulfill({json:DOC}):mode==='doc2'?r.fulfill({json:DOC2}):mode==='404'?r.fulfill({status:404,body:'nope'}):mode==='html'?r.fulfill({contentType:'text/html',body:'<html>hi</html>'}):r.abort());
 const p=await c.newPage();p.on('pageerror',e=>errs.push(e.message));
 await p.goto(U);await p.waitForTimeout(900);
 await plan(p,'体育西路','公园前');
 const top=await texts(p,'#res > .notice');await p.screenshot({path:D+'/notices_route.png',fullPage:true});
 ok(has(top,'a')&&has(top,'b'),'route banners show the line closure and the passed-through station: '+top.replace(/\n/g,' | '));
 ok(!['c','d','e','f','g','m1','m2','m3','m4'].some(x=>has(top,x)),'no other city, expired, later, other line or not-downloaded notices');
 ok(/from 11 Jan/.test(top),'a notice not active yet says when it starts');
 ok(await p.locator('#res > .notice a[href="https://example.org/a"]').innerText().catch(()=>'')==='source','banner links its source');
 const dd=await p.evaluate(()=>[LX.noticeHTML({from:'2027-01-11',to:'',en:'Opens at 12:00 on 11 Jan.',zh:'1月11日开通',src:'https://e.org'},new Date()),LX.noticeHTML({from:'2027-01-11',to:'',en:'Opens soon.',zh:'',src:'https://e.org'},new Date())]);
 ok(!/\(from 11 Jan\)/.test(dd[0])&&/\(from 11 Jan\)/.test(dd[1]),'no second "from" date when the text already gives it');
 // a changed notices file keeps what's on screen: open lists, typed text, scroll
 await p.locator('#res details').first().evaluate(d=>d.open=true);await p.locator('#res .sx-else input').fill('天河城');await p.evaluate(()=>window.scrollTo(0,600));
 mode='doc2';await c.clock.setFixedTime(new Date('2027-01-08T10:02:00+08:00'));await p.evaluate(()=>window.dispatchEvent(new Event('online')));await p.waitForTimeout(600);
 const kept=await p.evaluate(()=>[document.querySelector('#res details').open,document.querySelector('#res .sx-else input').value,Math.round(scrollY)]);
 ok(has(await texts(p,'#res > .notice'),'h')&&kept[0]&&kept[1]==='天河城'&&kept[2]===600,'new notices arrive without losing what’s on screen: '+kept);mode='doc';
 const stepN=await texts(p,'#res ol.steps li .notice');ok(has(stepN,'a')&&has(stepN,'b'),'repeated on the step that rides Line 1');
 const tch=await p.evaluate(()=>{const t=LX.routeTouch(LX.stepsOf(LX.trips('GZ:体育西路','GZ:公园前',0)[0],'GZ:公园前'));return [t.st.has('GZ:农讲所'),t.ln.has('GZ1'),t.city.has('GZ')]});
 ok(tch.every(Boolean),'routeTouch has passed stations, lines and cities: '+tch);
 ok(await p.evaluate(()=>{try{return LX.noticesFor([{k:'arrive',at:'XA:钟楼'},{k:'ride',line:'XA2',ids:['XA:钟楼','XA:北大街']}],LX.NOTES.doc,new Date()).length>=0}catch(e){return false}}),'unknown ids don\'t throw');
 ok(JSON.parse(await p.evaluate(()=>localStorage.getItem('lin-notices'))||'{}').doc?.notices?.length===8,'saved for offline use (well-formed notices only)');
 // step-by-step view: the first card carries the notices
 await p.click('#gear');await p.click('#easybtn');await p.click('#sheet [data-done]');await p.waitForTimeout(400);
 const card=await texts(p,'#res .ecard');ok(has(card,'a')&&has(card,'b'),'step-by-step: first card shows the notices');
 ok(await p.locator('#res > .notice').count()===0,'step-by-step: no second copy above the card');
 await p.click('#gear');await p.click('#easybtn');await p.click('#sheet [data-done]');await p.waitForTimeout(300);
 // coming back to the app re-checks (installed apps are resumed, not restarted)
 mode='doc2';await c.clock.setFixedTime(new Date('2027-01-08T10:05:00+08:00'));
 await p.evaluate(()=>{Object.defineProperty(document,'visibilityState',{value:'visible',configurable:true});document.dispatchEvent(new Event('visibilitychange'))});
 await p.waitForTimeout(600);ok(has(await texts(p,'#res > .notice'),'h'),'returning to the app fetches new notices');mode='doc';
 // Help
 await p.click('#t-help');await p.click('[data-h=notices]');await p.waitForTimeout(300);
 const h=await p.locator('#h-notices').innerText();await p.screenshot({path:D+'/notices_help.png',fullPage:true});
 ok(['a','b','c','e','f','g'].every(x=>has(h,x))&&!['d','m1','m2','m3','m4'].some(x=>has(h,x)),'Help lists current and next-30-day notices, not expired ones');
 ok(/Guangzhou/.test(h)&&/Shenzhen/.test(h)&&/Last checked/.test(h),'Help groups by city and says when it last checked');
 // bad responses keep the saved copy
 for(const m of ['404','html']){mode=m;await p.reload();await p.waitForTimeout(900);await p.click('#t-route').catch(()=>{});await plan(p,'体育西路','公园前');
  ok(has(await texts(p,'#res > .notice'),'a'),'after a '+m+' response the saved notices still show')}
 await c.close();
 // first run offline: nothing saved, nothing shown, no errors
 const c2=await ctx(b,r=>r.abort());const p2=await c2.newPage();p2.on('pageerror',e=>errs.push(e.message));
 await p2.goto(U);await p2.waitForTimeout(900);await plan(p2,'体育西路','公园前');
 ok(await p2.locator('#res .notice').count()===0&&/Walk|Take|Ride|Line/.test(await p2.locator('#res').innerText()),'offline first run: route, no banners');
 await p2.click('#t-help');await p2.click('[data-h=notices]');await p2.waitForTimeout(200);
 ok(/Not checked yet — connect to the internet/.test(await p2.locator('#h-notices').innerText()),'Help says not checked yet');
 await b.close();console.log(bad.length?'FAILED: '+bad.length:'all passed');console.log('ERR',JSON.stringify(errs));process.exit(bad.length||errs.length?1:0)})();
