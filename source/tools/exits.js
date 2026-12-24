// Exits and places in the downloadable cities, the Help > Finding a station wording, and built-in data unchanged.
// Needs the site served from the repository root: python3 -m http.server 8765   then   node source/tools/exits.js [shots-folder]
const {chromium,devices}=require('playwright');const U=process.env.U||'http://localhost:8765/',D=process.argv[2]||'.';
const bad=[],ok=(c,m)=>{console.log((c?'✓ ':'✗ ')+m);if(!c)bad.push(m)};
(async()=>{const b=await chromium.launch();const c=await b.newContext({...devices['iPhone 13'],deviceScaleFactor:1,serviceWorkers:'block'});
 await c.addInitScript(()=>{localStorage.setItem('lin-setup','1');localStorage.setItem('lin-news','off');localStorage.setItem('lin-intro','none')});
 const p=await c.newPage();const errs=[];p.on('pageerror',e=>errs.push(e.message));
 await p.goto(U);await p.waitForTimeout(800);
 // a sight in a city that isn't downloaded: search offers the city
 await p.fill('#to','Giant Wild Goose');await p.waitForTimeout(300);
 const sug=await p.locator('.sug .pk').first().innerText().catch(()=>'');
 ok(/not downloaded/.test(sug)&&/Xi.an/.test(sug),'search offers the Xi’an download for a sight: '+sug.replace(/\n/g,' '));
 await p.keyboard.press('Enter');await p.waitForTimeout(300);
 await Promise.all([p.waitForNavigation(),p.click('[data-get]')]).catch(()=>{});await p.waitForTimeout(1500);
 ok((await p.evaluate(()=>Object.keys(LX.HAVE))).includes('XA'),'Xi’an downloaded');
 // plan to the sight: route ends with the exit and the walk
 for(const [f,v] of [['#from','钟楼'],['#to','Giant Wild Goose Pagoda']]){await p.fill(f,v);await p.waitForTimeout(300);await p.keyboard.press('Enter');await p.waitForTimeout(300)}
 await p.waitForTimeout(500);const res=await p.locator('#res').innerText();await p.screenshot({path:D+'/exits_route.png',fullPage:true});
 ok(/use exit [A-Z]\d*/.test(res),'route says which exit: '+(res.match(/📍 For [^\n]*/)||[''])[0]);
 ok(/about \d+(\.\d)? ?(m|km)/.test(res),'route gives the walk to the sight');
 const ex=await p.locator('#res .exits li').allInnerTexts();
 ok(ex.length>=2&&ex.some(t=>/(north|south|east|west)/.test(t)),'station exit list: '+ex.slice(0,3).join(' | '));
 // built-in data exactly as before
 const bi=await p.evaluate(()=>[JSON.stringify(LX.EXITS['GZ:杨箕']),JSON.stringify((LX.PLACES.find(x=>x.en==='Canton Tower')||{}).id)]);
 ok(bi[0]==='[["A","Zhongshan Yilu"],["B","Zhongshan Yilu Interchange"],["C","Zhongshan Yilu"],["D","Zhongshan Yilu"],["F","Gonghe Lu"]]','built-in exits as they should be: '+bi[0]);
 ok(bi[1]==='"GZ:广州塔"','built-in place unchanged: '+bi[1]);
 // Help: Amap first; What's missing names cities without exit data
 await p.click('#t-help');await p.click('[data-h=find]');await p.waitForTimeout(200);
 const first=await p.locator('#h-find a').first().getAttribute('href').catch(()=>'');const lead=await p.locator('#h-find').innerText();
 ok(/uri\.amap\.com/.test(first||'')&&/Not in Lin Express/.test(lead),'Finding a station leads with Amap: '+first);
 ok(/in most cities/.test(lead),'Finding a station doesn’t promise places in every city');
 await p.screenshot({path:D+'/exits_help.png'});
 await p.click('.hsec:not([hidden]) .hback');await p.click('[data-h=gaps]');await p.waitForTimeout(200);
 const gaps=await p.locator('#h-gaps').innerText().catch(()=>'');
 ok(/Station exits/.test(gaps),'What’s missing names cities without exits');
 ok(/Places to search: only a few/.test(gaps)&&/Wuyishan/.test(gaps),'What’s missing names cities with few places to search');
 console.log('ERR',[...bad,...errs]);await b.close();process.exit(bad.length||errs.length?1:0)})();
