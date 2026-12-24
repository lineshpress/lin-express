// Lines with an opening or closing time: the app uses whichever applies when it starts (Guangzhou Line 12 / 13, 30 Dec 2026).
// Needs the site served from the repository root: python3 -m http.server 8765   then   node source/tools/opening.js [shots-folder]
const {chromium,devices}=require('playwright');const U=process.env.U||'http://localhost:8765/',D=process.argv[2]||'.';
const bad=[],ok=(c,m)=>{console.log((c?'✓ ':'✗ ')+m);if(!c)bad.push(m)};
async function at(b,when){const c=await b.newContext({...devices['iPhone 13'],deviceScaleFactor:1,serviceWorkers:'block',timezoneId:'Asia/Shanghai'});
 await c.clock.setFixedTime(new Date(when));await c.addInitScript(()=>{localStorage.setItem('lin-setup','1');localStorage.setItem('lin-news','off');localStorage.setItem('lin-intro','none')});
 await c.route('**/notices.json',r=>r.fulfill({json:{updated:'2026-12-21',notices:[]}}));
 const p=await c.newPage();p.on('pageerror',e=>errs.push(e.message));await p.goto(U);await p.waitForTimeout(800);return [c,p]}
const errs=[];
const info=p=>p.evaluate(()=>{const t=LX.trips('GZ:广州体育馆','GZ:二沙岛',0)[0],t2=LX.trips('GZ:鸦岗'in LX.ST?'GZ:鸦岗':'GZ:天河公园','GZ:新沙',0)[0];
 return {lines:['GZ12','GZ12W','GZ12E','GZ13','GZ13S'].filter(id=>LX.LN[id]),jt:!!LX.ST['GZ:景泰'],yg:!!LX.ST['GZ:鸦岗'],
  via12:t?t.legs.filter(l=>l.line).map(l=>l.line):[],t:t?Math.round(t.t):0,gz13:LX.LN.GZ13?LX.LN.GZ13.st.length:0,
  l13:Math.round(LX.trips('GZ:天河公园','GZ:新沙',0)[0].t*10),
  sug:LX.search('Jingtai').map(x=>x.id||'').slice(0,3),walk:!!t2}});
(async()=>{const b=await chromium.launch();
 let [c,p]=await at(b,'2026-12-30T11:59:00+08:00');let r=await info(p);
 ok(r.lines.join()==='GZ12W,GZ12E,GZ13S','before noon on 30 Dec: Line 12 West/East and the short Line 13: '+r.lines);
 ok(!r.jt&&!r.yg,'new stations hidden before they open');const l13=r.l13;ok(!r.via12.includes('GZ12'),'no route on the unopened section: '+r.via12);
 ok(r.sug.every(id=>id!=='GZ:景泰'),'search doesn’t offer a station that isn’t open yet');await c.close();
 [c,p]=await at(b,'2026-12-30T12:01:00+08:00');r=await info(p);
 ok(r.lines.join()==='GZ12,GZ13','after opening: one Line 12 and the long Line 13: '+r.lines);
 ok(r.jt&&r.yg,'new stations appear');ok(r.l13===l13,'Line 13 times the same before and after the switch: '+l13/10+' / '+r.l13/10+' min');ok(r.via12.length===1&&r.via12[0]==='GZ12','Guangzhou Gymnasium → Ersha Island straight along Line 12: '+r.via12+' ('+r.t+' min)');
 ok(r.gz13===34,'Line 13 runs Yagang – Xinsha, 34 stations: '+r.gz13);ok(r.walk,'Yagang → Xinsha has a route');
 await p.fill('#from','广州体育馆');await p.waitForTimeout(300);await p.keyboard.press('Enter');await p.fill('#to','二沙岛');await p.waitForTimeout(300);await p.keyboard.press('Enter');await p.waitForTimeout(500);
 const res=await p.locator('#res').innerText();await p.screenshot({path:D+'/opening_after.png',fullPage:true});
 ok(/Line 12/.test(res)&&!/Line 12 \((West|East)\)/.test(res),'route list names Line 12');await c.close();
 await b.close();console.log(bad.length?'FAILED: '+bad.length:'all passed');console.log('ERR',JSON.stringify(errs));process.exit(bad.length||errs.length?1:0)})();
