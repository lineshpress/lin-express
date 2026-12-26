// The China app's real trip screen and guide, as a starting point for the look of a sample.
// node look.js OUT_DIR   (from the repo root; needs index.html there) -> trip.html, guide.html (icons and pictures cut out), trip.png, guide.png
// The styles are source/looks.css (@dark in it stands for the dark colours; the built index.html has the finished stylesheet).
const {chromium}=require('playwright'),fs=require('fs'),path=require('path');
(async()=>{const out=process.argv[2];if(!out)throw new Error('node look.js OUT_DIR');fs.mkdirSync(out,{recursive:true});
const b=await chromium.launch(),p=await(await b.newContext({viewport:{width:412,height:891},isMobile:true,hasTouch:true})).newPage();
await p.addInitScript(()=>{for(const [k,v] of Object.entries({'lin-setup':'1','lin-news':'off','lin-insthide':'1','lin-intro':'none'}))localStorage.setItem(k,v)});
await p.goto('file://'+path.resolve('index.html'));await p.waitForFunction(()=>window.LX);
await p.evaluate(()=>LX.places(['GZ:体育西路','GZ:广州塔']));await p.waitForTimeout(800);
const clean=h=>h.replace(/data:[^"')]+/g,'DATA').replace(/<svg id="map"[\s\S]*?<\/svg>/g,'<svg id="map"/>').replace(/<svg class="i"[\s\S]*?<\/svg>/g,'<svg class="i"/>');
fs.writeFileSync(out+'/trip.html',clean(await p.evaluate(()=>['header','#route .plan','nav'].map(s=>document.querySelector(s).outerHTML).join('\n\n'))));await p.screenshot({path:out+'/trip.png'});
await p.locator('[data-guide]').first().click();await p.waitForTimeout(700);
fs.writeFileSync(out+'/guide.html',clean(await p.evaluate(()=>document.querySelector('.ovl.guide').outerHTML)));await p.screenshot({path:out+'/guide.png'});
await b.close();console.log('ok',fs.readdirSync(out).join(' '))})().catch(e=>{console.error(e.message);process.exit(1)});
