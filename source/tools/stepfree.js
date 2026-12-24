// Step-free exits: ♿ lift tags in "Which exit?", the luggage hint on trips from a railway station or airport, lift phrases.
// Needs the site served from the repository root: python3 -m http.server 8765   then   node source/tools/stepfree.js [shots-folder]
const {chromium,devices}=require('playwright');const U=process.env.U||'http://localhost:8765/',D=process.argv[2]||'.';
const bad=[],ok=(c,m)=>{console.log((c?'✓ ':'✗ ')+m);if(!c)bad.push(m)};
(async()=>{const b=await chromium.launch();const c=await b.newContext({...devices['iPhone 13'],deviceScaleFactor:1,serviceWorkers:'block'});
 await c.addInitScript(()=>{localStorage.setItem('lin-setup','1');localStorage.setItem('lin-news','off');localStorage.setItem('lin-intro','none')});
 await c.route('**/notices.json',r=>r.fulfill({json:{updated:'2026-12-21',notices:[]}}));
 const p=await c.newPage();const errs=[];p.on('pageerror',e=>errs.push(e.message));await p.goto(U);await p.waitForTimeout(800);
 const go=async(a,z)=>{await p.evaluate(([a,z])=>{LX.pick('from',a,true);LX.pick('to',z,true)},[a,z]);await p.waitForTimeout(300);return p.locator('#res').innerText()};
 const S=await p.evaluate(()=>{const E=LX.EXITS,gz=Object.keys(E).filter(k=>k.startsWith('GZ:')&&LX.ST[k]);
  const mixed=gz.find(k=>E[k].some(e=>e[2]===1)&&E[k].some(e=>e[2]===0)),none=gz.find(k=>!E[k].some(e=>e[2]===1)),
   two=Object.keys(E).find(k=>LX.ST[k]&&E[k].filter(e=>e[2]===1).length>=2),bare=Object.keys(LX.ST).find(k=>k.startsWith('GZ:')&&!E[k]&&!LX.ST[k].kind&&!LX.ST[k].est);
  return {mixed,none,two,bare,m1:E[mixed].filter(e=>e[2]===1).map(e=>e[0]),m0:E[mixed].filter(e=>e[2]===0).map(e=>e[0]),t1:two&&E[two].filter(e=>e[2]===1).map(e=>e[0])}});
 console.log('stations:',JSON.stringify(S));
 // from the railway station to a station with a step-free exit
 let res=await go('R:广州南',S.mixed);await p.screenshot({path:D+'/stepfree_route.png',fullPage:true});
 ok(new RegExp('With luggage\\? Exits? '+S.m1[0]+'\\b.*step-free').test(res),'luggage hint names the step-free exit: '+(res.match(/With luggage[^\n]*/)||[''])[0]);
 const li=await p.locator('#res .exits li').evaluateAll(l=>l.map(x=>x.textContent));console.log(JSON.stringify(li));
 ok(li.some(t=>t.startsWith(S.m1[0])&&/♿ step-free/.test(t)),'step-free exit tagged ♿ step-free');ok(li.some(t=>t.startsWith(S.m0[0])&&/steps/.test(t)),'steps-only exit says steps');
 ok(li.filter(t=>/♿ step-free/.test(t)).length===S.m1.length,'only flagged exits are tagged');
 // ordinary trip: no luggage hint
 res=await go('GZ:广州南站',S.mixed);ok(/With luggage/.test(res),'luggage hint from the metro station at the railway station');
 res=await go('GZ:体育西路',S.mixed);ok(!/With luggage/.test(res),'no luggage hint from an ordinary metro station');
 // from the railway station to a station with exits but none step-free: generic line, also under the list
 res=await go('R:广州南',S.none);ok(/With luggage\? Most stations have a lift at one exit: follow the 无障碍电梯/.test(res),'generic luggage line where none is known');
 ok(!/Most stations have a lift/.test(await p.locator('#res .exits').evaluate(e=>e.textContent)),'and only there, not again under the list');
 res=await go('GZ:体育西路',S.none);ok(/Most stations have a lift at one exit/.test(await p.locator('#res .exits').evaluate(e=>e.textContent)),'without luggage the exit list ends with the 无障碍电梯 line');
 // a station with no exit list at all
 res=await go('R:广州南',S.bare);ok(/With luggage\? Most stations/.test(res),'station without an exit list: generic line ('+S.bare+')');
 // the place's own step-free exit comes first
 const h=await p.evaluate(S=>LX.luggageHTML(S.two,{en:'X',zh:'X',id:S.two,ex:S.t1[S.t1.length-1]}),S);
 ok(new RegExp('Exits '+S.t1[S.t1.length-1]+' and .*step-free').test(h.replace(/<[^>]+>/g,'')),'the place’s exit is named first: '+h.replace(/<[^>]+>/g,''));
 // step-by-step view: last card
 await go('R:广州南',S.mixed);await p.click('#gear');await p.click('#easybtn');await p.click('#sheet [data-done]');await p.waitForTimeout(300);
 for(let i=0;i<15&&await p.locator('#en:not([disabled])').count();i++){await p.click('#en');await p.waitForTimeout(80)}
 ok(/With luggage/.test(await p.locator('#res .ecard').innerText()),'step-by-step: last card has the hint');await p.click('#gear');await p.click('#easybtn');await p.click('#sheet [data-done]');
 // phrases and the staff card
 await p.click('#t-help');await p.click('[data-h=signs]');const ph=await p.locator('#phr').innerText();
 ok(/无障碍电梯/.test(ph)&&/电梯在哪里/.test(ph),'Signs & words: 无障碍电梯 and 电梯在哪里');
 await p.click('.hsec:not([hidden]) .hback');await p.click('[data-h=ask]');await p.click('#liftbtn');await p.waitForTimeout(200);
 ok(/请问，无障碍电梯在哪里/.test(await p.locator('#ovl').innerText()),'Ask for help: Where is the lift? card');
 await b.close();console.log(bad.length?'FAILED: '+bad.length:'all passed');console.log('ERR',JSON.stringify(errs));process.exit(bad.length||errs.length?1:0)})();
