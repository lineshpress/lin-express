// Check a city pack by planning trips with the real app.
// Serve the repository root (python3 -m http.server 8765), then:
//   node source/tools/citytrips.js SH (or SH,BJ,CNR to load several packs) "人民广场>迪士尼" "虹桥火车站>浦东1号2号航站楼" …
// Each trip prints its time, changes, fare and the lines ridden. Stations are zh names in that city
// (or full ids such as R:武汉). Exits non-zero on a page error or a trip with no route.
const {chromium}=require('playwright');
const U=process.env.U||'http://localhost:8765/',[codes,...pairs]=process.argv.slice(2),code=codes.split(',')[0];   // BJ,SH,CNR loads several packs
(async()=>{const b=await chromium.launch(),p=await b.newPage(),errs=[];p.on('pageerror',e=>errs.push(e.message));
 await p.addInitScript(()=>{localStorage.setItem('lin-setup','1');localStorage.setItem('lin-news','off');localStorage.setItem('lin-intro','none')});
 await p.goto(U);await p.waitForTimeout(600);
 for(const c of codes.split(','))await p.evaluate(async c=>{const pk=await (await fetch('packs/'+c+'.json',{cache:'no-store'})).json();
   await new Promise((ok,no)=>{const r=indexedDB.open('lin-packs');r.onsuccess=()=>{const t=r.result.transaction('packs','readwrite');
     t.objectStore('packs').put(pk);t.oncomplete=ok;t.onerror=no};r.onerror=no})},c);
 await p.reload();await p.waitForTimeout(900);
 const out=await p.evaluate(([c,pairs])=>{const X=window.LX,id=z=>z.includes(':')?z:c+':'+z;
   const lines=Object.values(X.LN).filter(L=>L.id.startsWith(c)||L.city===c);
   const res=[`${c}: ${lines.length} lines, ${Object.keys(X.ST).filter(k=>k.startsWith(c+':')).length} stations`];
   for(const pr of pairs){const [a,z]=pr.split('>').map(id);
     if(!X.ST[a]||!X.ST[z]){res.push(`✗ ${pr}: unknown station ${!X.ST[a]?a:z}`);continue}
     const t=X.trip(a,z,0);if(!t){res.push(`✗ ${pr}: no route`);continue}
     const ride=t.legs.filter(l=>l.line).map(l=>`${X.LN[l.line].name} ${X.LN[l.line].st[l.idx[0]].split(':')[1]}→${X.LN[l.line].st[l.idx[l.idx.length-1]].split(':')[1]}`);
     res.push(`✓ ${pr}: ${Math.round(t.t)} min, ${t.xf} change${t.xf==1?'':'s'}, ${X.fareText(t)} | ${ride.join(' · ')}`)}
   return res},[code,pairs]);
 out.forEach(l=>console.log(l));if(errs.length)console.log('ERR',errs);
 await b.close();process.exit(errs.length||out.some(l=>l.startsWith('✗'))?1:0)})();
