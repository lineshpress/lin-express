// Detour check: from each city's busiest station, plan a trip to every other station of the city and flag trips much slower
// than the distance suggests (a missing transfer or a wrong link). Needs the site served from the repository root:
// python3 -m http.server 8765   then   node source/tools/detour.js
const {chromium}=require('playwright');const U=process.env.U||'http://localhost:8765/';
(async()=>{const b=await chromium.launch();const c=await b.newContext({serviceWorkers:'block'});const p=await c.newPage();
 await p.goto(U);await p.waitForTimeout(800);await Promise.all([p.waitForNavigation().catch(()=>{}),p.click('#sugo')]);await p.waitForTimeout(800);
 await p.evaluate(async()=>{for(const id of [...Object.keys(LX.PKX.cities),...Object.keys(LX.PKX.rail)]){const r=await fetch('packs/'+id+'.json');await LX.IDB.put(await r.json())}});
 await p.reload();await p.waitForFunction(()=>window.LX&&LX.G);
 const out=await p.evaluate(()=>{const ST=LX.ST,hav=(a,b)=>{const r=Math.PI/180,d1=(b[0]-a[0])*r,d2=(b[1]-a[1])*r;return 12742*Math.asin(Math.sqrt(Math.sin(d1/2)**2+Math.cos(a[0]*r)*Math.cos(b[0]*r)*Math.sin(d2/2)**2))};
  const by={};for(const s of Object.values(ST))if(s.kind!=='rail'&&s.ll&&!s.est)(by[s.city]=by[s.city]||[]).push(s);
  const bad=[];let n=0;
  for(const [city,ss] of Object.entries(by)){const hub=ss.reduce((a,s)=>s.lines.length>a.lines.length?s:a,ss[0]);
   for(const s of ss){if(s===hub)continue;n++;let t;try{t=LX.trip(hub.id,s.id,0)}catch(e){bad.push([city,hub.id,s.id,'ERROR '+e.message]);continue}
    if(!t){bad.push([city,hub.id,s.id,'no route']);continue}
    const km=hav(hub.ll,s.ll),min=t.t;const lim=25+km*4.5;   // ~13 km/h door to door, plus waiting
    if(min>lim)bad.push([city,hub.id,s.id,Math.round(min)+' min for '+km.toFixed(1)+' km',t.legs.map(l=>l.line||l.kind).join(' > ')])}}
  return {n,bad}});
 console.log('trips checked:',out.n);out.bad.forEach(x=>console.log(x.join(' | ')));console.log(out.bad.length,'flagged');await b.close()})();
