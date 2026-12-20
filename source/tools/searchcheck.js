// Search check: every station can be found by its English and Chinese name, both with nothing downloaded (search must
// offer the right download) and with everything downloaded (the station itself must be in the results).
// Needs the site served from the repository root: python3 -m http.server 8765   then   node source/tools/searchcheck.js
const {chromium}=require('playwright');const U=process.env.U||'http://localhost:8765/';
(async()=>{const b=await chromium.launch();const c=await b.newContext({serviceWorkers:'block'});const p=await c.newPage();
 await p.goto(U);await p.waitForTimeout(800);await Promise.all([p.waitForNavigation().catch(()=>{}),p.click('#sugo')]);await p.waitForTimeout(800);
 const ids=await p.evaluate(()=>[...Object.keys(LX.PKX.cities),...Object.keys(LX.PKX.rail)]);
 const packs={};for(const id of ids)packs[id]=await (await fetch(U+'packs/'+id+'.json')).json();
 // 1. nothing downloaded
 const none=await p.evaluate(packs=>{const bad=[];const own={};
  for(const [id,pk] of Object.entries(packs))for(const s of pk.stations)if(!LX.ST[s.id])(own[s.id]=own[s.id]||{s,ps:[]}).ps.push(id);
  const offered=(q,ps)=>LX.search(q).some(x=>x.pack&&ps.includes(x.pack));
  for(const {s,ps} of Object.values(own))for(const [q,cq] of [[s.en,(LX.PKX.cities[ps[0]]||{}).en+' '+s.en],[s.zh,(LX.PKX.cities[ps[0]]||{}).zh+s.zh]]){const r=LX.search(q);
    if(!offered(q,ps)&&!(LX.PKX.cities[ps[0]]&&offered(cq,ps)))bad.push(`${s.id} "${q}" offers ${r.filter(x=>x.pack).map(x=>x.pack).join(',')||'nothing'} (in ${ps.join(',')})`)}
  return {n:Object.keys(own).length,bad}},packs);
 console.log(`Nothing downloaded: ${none.n} stations, ${none.bad.length} not offered`);none.bad.slice(0,400).forEach(x=>console.log('  '+x));
 // 2. everything downloaded
 await p.evaluate(async packs=>{for(const pk of Object.values(packs))await LX.IDB.put(pk)},packs);await p.reload();await p.waitForFunction(()=>window.LX&&LX.G);
 const all=await p.evaluate(()=>{const bad=[];let n=0;for(const s of Object.values(LX.ST)){if(s.hide)continue;n++;
   const C=LX.D.cities[s.city]||[];for(const [q,cq] of [[s.en,C[0]+' '+s.en],[s.zh,(C[1]||'')+s.zh]]){const r=LX.search(q);if(!r.some(x=>x.id===s.id)&&!LX.search(cq).some(x=>x.id===s.id))bad.push(`${s.id} "${q}" → ${r.slice(0,3).map(x=>x.id||x.pack).join(', ')||'nothing'}`)}}return {n,bad}});
 console.log(`Everything downloaded: ${all.n} stations, ${all.bad.length} searches missed the station`);all.bad.slice(0,60).forEach(x=>console.log('  '+x));
 await b.close()})();
