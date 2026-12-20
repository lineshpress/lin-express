// Lin Express offline cache. The version changes whenever the app changes.
const V='lin-express-3c4c4ae877';
const FILES=['./','./index.html','./manifest.webmanifest','./icon-192.png','./icon-512.png','./apple-touch-icon.png','./maps/gz.jpg','./maps/fs.jpg','./maps/sz.jpg','./maps/dg.jpg','./maps/hk.jpg','./maps/mo.jpg'];
self.addEventListener('install',e=>{e.waitUntil(caches.open(V).then(c=>Promise.all(FILES.map(async u=>{
  const r=await fetch(u+'?v=3c4c4ae877',{cache:'reload'});if(!r.ok)throw new Error(u+' '+r.status);
  if(u==='./'||u==='./index.html'){if(!(await r.clone().text()).includes("APPV='3c4c4ae877'"))throw new Error('old copy of '+u)}
  await c.put(u,r)}))))});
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
