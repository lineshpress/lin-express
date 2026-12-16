"""Build Lin Express.

Reads source/template.html, source/data.json and the map images, then writes:
  - the installable site into the repository root (index.html, sw.js, manifest, icons)
  - a single offline file, source/build/lin-express.html (not committed)
Run from anywhere:  python3 source/tools/build.py
"""
import base64, hashlib, json, os
from PIL import Image, ImageDraw

SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
ROOT = os.path.join(SRC, '..')
def src(p): return os.path.join(SRC, p)
def root(p): return os.path.join(ROOT, p)
def b64(p, mime): return 'data:%s;base64,%s' % (mime, base64.b64encode(open(src(p), 'rb').read()).decode())

# 1. Single self-contained file
data = open(src('data.json')).read().replace('</', '<\\/')
t = open(src('template.html')).read()
t = t.replace('/*DATA*/', data)
t = t.replace('/*GZIMG*/', b64('gz_map.jpg', 'image/jpeg'))
t = t.replace('/*SZIMG*/', b64('sz_map.jpg', 'image/jpeg'))
icon_inline = b64('icon.png', 'image/png')
t = t.replace('/*ICON*/', icon_inline)
single = t.replace('<!--PWA-->', '')
os.makedirs(src('build'), exist_ok=True)
open(src('build/lin-express.html'), 'w').write(single)

# 2. Icons, drawn at full size
def icon(size, name):
    S = size * 4; im = Image.new('RGB', (S, S), '#16181d'); d = ImageDraw.Draw(im); f = S / 180
    for x0, c in [(34, '#f5d142'), (64, '#c8003c'), (94, '#00b140'), (124, '#e07020')]:
        d.rounded_rectangle([x0 * f, 40 * f, (x0 + 22) * f, 140 * f], radius=7 * f, fill=c)
    im.resize((size, size), Image.LANCZOS).save(root(name), optimize=True)
icon(180, 'apple-touch-icon.png'); icon(192, 'icon-192.png'); icon(512, 'icon-512.png')

# 3. Installable page: file icons + manifest link
h = single.replace('<link rel="apple-touch-icon" href="%s">' % icon_inline,
                   '<link rel="manifest" href="manifest.webmanifest"><link rel="apple-touch-icon" href="apple-touch-icon.png">')
h = h.replace('<link rel="icon" href="%s">' % icon_inline, '<link rel="icon" href="icon-192.png">')
assert 'manifest.webmanifest' in h
open(root('index.html'), 'w').write(h)

man = {"name": "Lin Express", "short_name": "Lin Express",
       "description": "Offline metro guide for Guangzhou and Shenzhen",
       "id": "./", "start_url": "./", "scope": "./", "display": "standalone",
       "background_color": "#16181d", "theme_color": "#16181d",
       "icons": [{"src": "icon-192.png", "sizes": "192x192", "type": "image/png", "purpose": "any"},
                 {"src": "icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any"},
                 {"src": "icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"}]}
open(root('manifest.webmanifest'), 'w').write(json.dumps(man, indent=2))

# 4. Service worker; its version is a hash of the app files, so any change triggers an update on phones
files = ['index.html', 'manifest.webmanifest', 'icon-192.png', 'icon-512.png', 'apple-touch-icon.png']
ver = hashlib.sha256(b''.join(open(root(f), 'rb').read() for f in files)).hexdigest()[:10]
sw = '''// Lin Express offline cache. The version changes whenever the app changes.
const V='lin-express-%s';
const FILES=['./','./index.html','./manifest.webmanifest','./icon-192.png','./icon-512.png','./apple-touch-icon.png'];
self.addEventListener('install',e=>{e.waitUntil(caches.open(V).then(c=>c.addAll(FILES.map(u=>new Request(u,{cache:'reload'})))))});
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
''' % ver
open(root('sw.js'), 'w').write(sw)
print('built version', ver)
