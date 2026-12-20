// Lin Express offline cache. The version changes whenever the app changes.
const V='lin-express-03004ed941';
const FILES=['./','./index.html','./manifest.webmanifest','./icon-192.png','./icon-512.png','./apple-touch-icon.png','./maps/gz-pre.webp','./maps/fs-pre.webp','./maps/sz-pre.webp','./maps/dg-pre.webp','./maps/hk-pre.webp','./maps/mo-pre.webp','./maps/gz.webp','./maps/fs.webp','./maps/sz.webp','./maps/dg.webp','./maps/hk.webp','./maps/mo.webp'];
self.addEventListener('install',e=>{e.waitUntil(caches.open(V).then(c=>Promise.all(FILES.map(async u=>{
  const r=await fetch(u+'?v=03004ed941',{cache:'reload'});if(!r.ok)throw new Error(u+' '+r.status);
  if(u==='./'||u==='./index.html'){if(!(await r.clone().text()).includes("APPV='03004ed941'"))throw new Error('old copy of '+u)}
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
