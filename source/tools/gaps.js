// Which railways does the app not know? Lists pairs of stations 60-420 km apart, on no line together, where a trip takes far longer than the distance explains.
// Most are true gaps on the ground. Read the timetable of the likely ones (rail_times.py a-b), then add the trains to rail_cn.py: long.js keeps them right from then on.
// (Shangrao to Fuzhou, 68 trains a day in an hour and a half, was once 5 hours here: nobody had read that page, so no other check could know.)
// Needs the site served from the repository root: python3 -m http.server 8765   then   node source/tools/gaps.js [out.json]
const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch(),run=async part=>{const p=await(await b.newContext({serviceWorkers:'block'})).newPage();
  await p.addInitScript(()=>{for(const [k,v] of Object.entries({'lin-setup':'1','lin-news':'off','lin-intro':'none'}))localStorage.setItem(k,v)});
  await p.goto('http://localhost:8765/index.html');await p.waitForFunction(()=>window.LX);
  await p.evaluate(async()=>LX.IDB.put(await(await fetch('packs/CNR.json')).json()));await p.reload();await p.waitForFunction(()=>window.LX&&LX.ST['R:北京西']);
  return p.evaluate(part=>{const on={};for(const l of Object.values(LX.LN))if(l.kind==='rail')for(const s of l.st)(on[s]=on[s]||new Set()).add(l.id);
    const suburb=/^(GZHZ|SUISHEN|GZPL|GZQY|GZDH|GZZH|JZR|GSR)$/,near=s=>s.ll[0]<23.6&&s.ll[1]>112.3&&s.ll[1]<114.6;   // round Guangzhou and Shenzhen the metro and the intercity lines join everything
    const S=Object.keys(on).map(i=>LX.ST[i]).filter(s=>s&&s.ll&&!s.hide&&!near(s)&&[...on[s.id]].some(x=>!suburb.test(x))),o=[];let n=0;
    const km=(a,b)=>Math.hypot((a.ll[0]-b.ll[0])*111,(a.ll[1]-b.ll[1])*111*Math.cos((a.ll[0]+b.ll[0])*.00873));
    for(let i=part;i<S.length;i+=4)for(let j=i+1;j<S.length;j++){const a=S[i],z=S[j],d=km(a,z);if(d<60||d>420||(a.ll[0]<20.2)!==(z.ll[0]<20.2)||[...on[a.id]].some(x=>on[z.id].has(x)))continue;n++;const t=LX.trips(a.id,z.id,0)[0],m=t?Math.round(t.t):9999;if(m>100+d*.55)o.push([a.id.slice(2),z.id.slice(2),Math.round(d),m,t?t.legs.filter(l=>l.line).map(l=>l.line).join(' '):''])}
    return {n,s:S.length,o}},part)};
  const r=await Promise.all([0,1,2,3].map(run)),o=r.flatMap(x=>x.o).sort((a,b)=>b[3]/(60+b[2]*.4)-a[3]/(60+a[2]*.4));
  console.log(r[0].s+' stations, '+r.reduce((s,x)=>s+x.n,0)+' pairs, '+o.length+' far slower than their distance');for(const x of o.slice(0,60))console.log(`  ${x[0]} – ${x[1]}: ${x[2]} km, ${x[3]} minutes (${x[4]})`);
  if(process.argv[2])require('fs').writeFileSync(process.argv[2],JSON.stringify(o));await b.close()})();
