// Lin Express offline cache. The version changes whenever the app changes.
const V='lin-express-4996fdf609';
const FILES=['./','./index.html','./news.json','./manifest.webmanifest','./icon-192.png','./icon-512.png','./apple-touch-icon.png','./maps/gz-pre.webp','./maps/fs-pre.webp','./maps/sz-pre.webp','./maps/dg-pre.webp','./maps/hk-pre.webp','./maps/mo-pre.webp','./maps/gz.webp','./maps/fs.webp','./maps/sz.webp','./maps/dg.webp','./maps/hk.webp','./maps/mo.webp'];
// the page and the small map previews first, so a first visit's Maps tab isn't waiting behind the full-size maps
const FULL=FILES.filter(u=>/\/maps\/.*\.webp$/.test(u)&&!/-pre\.webp$/.test(u));
self.addEventListener('install',e=>{e.waitUntil(caches.open(V).then(async c=>{const get=async u=>{
  const r=await fetch(u+'?v=4996fdf609',{cache:'reload'});if(!r.ok)throw new Error(u+' '+r.status);
  if(u==='./'||u==='./index.html'){if(!(await r.clone().text()).includes("APPV='4996fdf609'"))throw new Error('old copy of '+u)}
  await c.put(u,r)};
  await Promise.all(FILES.filter(u=>!FULL.includes(u)).map(get));await Promise.all(FULL.map(get))}))});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k.startsWith('lin-express-')&&k!==V).map(k=>caches.delete(k)))).then(()=>self.clients.claim()))});
self.addEventListener('message',e=>{if(e.data==='skip')self.skipWaiting()});
self.addEventListener('fetch',e=>{
  const r=e.request; if(r.method!=='GET'||new URL(r.url).origin!==location.origin)return;
  e.respondWith((async()=>{
    const c=await caches.open(V);
    let hit=await c.match(r,{ignoreSearch:true}); if(hit)return hit;
    if(r.mode==='navigate'){hit=await c.match('./index.html'); if(hit)return hit;}
    return fetch(r);
  })());
});
