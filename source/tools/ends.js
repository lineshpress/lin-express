// A trip that starts or ends on foot (off a train, to a ferry pier) must not count being early and waiting for a train nobody takes.
// Needs the site served from the repository root: python3 -m http.server 8765   then   node source/tools/ends.js
const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch(),errs=[];const c=await b.newContext({serviceWorkers:'block',viewport:{width:412,height:891}});
  await c.addInitScript(()=>{for(const [k,v] of Object.entries({'lin-setup':'1','lin-news':'off','lin-intro':'none','lin-insthide':'1'}))localStorage.setItem(k,v)});
  const p=await c.newPage();p.on('pageerror',e=>errs.push('page error '+e.message));const ok=(v,m)=>{console.log((v?'ok   ':'FAIL ')+m);if(!v)errs.push(m)};
  await p.goto('http://localhost:8765/index.html');await p.waitForFunction(()=>window.LX);
  const T=(a,z)=>p.evaluate(([a,z])=>{const t=LX.trip(a,z,0);if(!t)return null;const l=LX.timeline(t);return {t:t.t,n:t.legs.length,legs:t.legs.map(x=>x.line?LX.LN[x.line].st[x.idx[0]]+'>'+LX.LN[x.line].st[x.idx[x.idx.length-1]]:x.from+'~'+x.to).join(' '),ride:t.legs.reduce((s,x)=>s+x.t,0),first:l[0].at}},[a,z]);
  for(const [a,z,m] of [['SZ:太子湾','T:蛇口邮轮中心',8],['T:蛇口邮轮中心','SZ:太子湾',8],['HK:上環','T:港澳碼頭',6],['T:外港碼頭','MO:外港碼頭',2],['R:珠海','MO:關閘',30],['MO:關閘','R:珠海',30],['R:横琴','MO:橫琴',20]]){const r=await T(a,z);ok(r&&r.n===1&&Math.abs(r.t-m)<.01,`${a} to ${z}: only the walk, ${m} minutes (${r&&Math.round(r.t)})`)}
  let r=await T('R:香港西九龍','HK:尖沙咀'),q=await T('HK:尖沙咀','R:香港西九龍');
  ok(r.t<40&&r.legs.startsWith('R:香港西九龍~'),`off the train at West Kowloon to Tsim Sha Tsui: ${Math.round(r.t)} minutes`);ok(q.t<40,`and to the station: ${Math.round(q.t)} minutes`);ok(r.first<.01,'the walk starts at once');
  const h=await T('GZ:广州南站','R:香港西九龍'),f=await T('GZ:广州南站','HK:柯士甸');ok(h.t-h.ride>30,`taking a train still means being early (${Math.round(h.t-h.ride)} minutes besides the ride)`);ok(Math.abs(f.t-h.t-8)<.01,'getting off there and walking to the metro: 8 minutes more');
  const x=await T('GZ:体育西路','MO:關閘'),y=await T('GZ:体育西路','R:珠海');ok(Math.abs(x.t-y.t-30)<.01,'over the border at the end of a train: only the crossing');
  const m=await p.evaluate(()=>{const t=LX.trip('GZ:体育西路','GZ:广州塔',0);return t.t-t.legs.reduce((s,x)=>s+x.t,0)});ok(Math.abs(m-3.5)<.01,`a metro trip still counts the wait for the first train (${m.toFixed(1)} minutes)`);
  // stations with another name that people change between on foot: positions alone don't say so
  for(const [a,z,w] of [['HK:機場','HK:中環','HK:香港~HK:中環'],['HK:尖沙咀','HK:紅磡','HK:尖沙咀~HK:尖東'],['SZ:红树湾','SZ:红树湾南','SZ:红树湾~SZ:红树湾南'],['GZ:中大','GZ:中大南门','GZ:中大~GZ:中大南门'],['GZ:冼村','GZ:黄埔大道','GZ:冼村~GZ:黄埔大道'],['SZ:民乐','SZ:梅林关','SZ:民乐~SZ:梅林关'],['GZ:广州南站','R:番禺','GZ:广州南站~R:番禺'],['MO:關閘','HK:機場','T:香港口岸~HK:機場'],['HK:東涌','HK:機場','HK:東涌~HK:機場']]){const r=await T(a,z);ok(r&&r.legs.includes(w),`${a} to ${z}: on foot between ${w} (${r&&r.legs})`)}
  // an airport line with its own high fare is for the airport only
  for(const [a,z] of [['HK:中環','HK:迪士尼'],['HK:香港','HK:九龍'],['R:香港西九龍','HK:東涌'],['GZ:广州南站','HK:中環']]){const r=await p.evaluate(([a,z])=>LX.trips(a,z,0).map(t=>t.legs.map(l=>l.line||'').join(' ')+' '+LX.fareText(t)),[a,z]);ok(r.length&&!r.some(x=>/HKAEL/.test(x)),`${a} to ${z}: no Airport Express (${r[0]})`)}
  for(const [a,z] of [['HK:中環','HK:機場'],['HK:博覽館','HK:九龍']]){const r=await T(a,z);ok(r.legs.includes(a==='HK:中環'?'HK:香港>HK:機場':'HK:博覽館>HK:九龍'),`${a} to ${z}: with it (${r.legs})`)}
  // every railway station and pier in the built-in cities that has a link: getting there or away on foot never takes longer than a trip through it
  const bad=await p.evaluate(()=>LX.D.links.filter(l=>LX.ST[l[0]]&&LX.ST[l[1]]).flatMap(l=>[[l[0],l[1],l[2]],[l[1],l[0],l[2]]]).filter(([a,z,m])=>{const t=LX.trip(a,z,0);return !t||t.t>m+.01}).map(x=>x.join(' ')));ok(!bad.length,'no link takes longer than its own minutes: '+bad.slice(0,4));
  await p.evaluate(()=>LX.places(['R:香港西九龍','HK:尖沙咀']));await p.waitForTimeout(200);const s=(await p.locator('.an').innerText()).replace(/\s+/g,' ');ok(/^[123]\d ?min/.test(s),'and the page says so: '+s.slice(0,40));
  await b.close();console.log('ERR',errs);process.exit(errs.length?1:0)})();
