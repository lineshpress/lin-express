"""Build Lin Express.

Reads source/template.html, source/data_base.json (from build_packs.py) and source/maps/*.jpg (published as WebP + preview, see webp_maps.py), then writes:
  - the installable site into the repository root (index.html, sw.js, manifest, icons)
  - a single offline file, source/build/lin-express.html (not committed)
Run from anywhere:  python3 source/tools/build.py
"""
import base64, hashlib, json, os, re, subprocess, sys
from PIL import Image, ImageDraw

SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
ROOT = os.path.join(SRC, '..')
def src(p): return os.path.join(SRC, p)
def root(p): return os.path.join(ROOT, p)
def b64(p, mime): return 'data:%s;base64,%s' % (mime, base64.b64encode(open(src(p), 'rb').read()).decode())

# 0. Region packs: packs/*.json and the built-in data (source/data_base.json)
subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'build_packs.py')], check=True)

# 1. Single self-contained file (maps inlined) and the installable page (maps as separate files)
MAPS = ['gz', 'fs', 'sz', 'dg', 'hk', 'mo']
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from webp_maps import export, prune
MX = {m: export(src('maps/%s.jpg' % m), root('maps'), m) for m in MAPS}
prune(root('maps'), MAPS)   # maps no longer built are taken off the site
data = open(src('data_base.json')).read().replace('</', '<\\/')
from lang import t2s
data = data[:data.rindex('}')] + ',"ts":' + json.dumps(t2s(data), ensure_ascii=False) + '}'
from lang import bundle
tpl = open(src('template.html')).read().replace('/*ZH*/', json.dumps(bundle('zh')[0], ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')).replace('/*DATA*/', data)
FONTS = [('Figtree', 'Figtree')]
tpl = tpl.replace('/*FONTS*/', ''.join("@font-face{font-family:'%s';font-style:normal;font-weight:400 800;font-display:swap;src:url(%s) format('woff2');unicode-range:U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+0304,U+0308,U+0329,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD}\n" % (n, b64('fonts/%s.woff2' % f, 'font/woff2')) for n, f in FONTS))
def dark(css):   # @dark{...} once in looks.css, here for "the phone is dark" and for "Dark chosen in the app"
    out, n = re.subn(r'@dark\{([^}]*)\}', lambda m: '@media (prefers-color-scheme:dark){:root:not([data-theme=light]){%s}}\n:root[data-theme=dark]{%s}' % (m[1], m[1]), css)
    assert n == 1, 'looks.css needs one @dark block'
    return out
tpl = tpl.replace('/*LOOKS*/', dark(open(src('looks.css')).read()))
import themes
import news
# JavaScript lets a second function take the place of the first without a word (a new openPop once broke the popup of the stations)
for m in re.finditer(r'<script(?![^>]*json)[^>]*>(.*?)</script>', tpl, re.S):
    fs = re.findall(r'^(?:async )?function (\w+)\(', m[1], re.M); two = sorted({f for f in fs if fs.count(f) > 1})
    if two: sys.exit('template.html: two functions with the same name: ' + ', '.join(two))
tpl = tpl.replace('/*NEWS*/', json.dumps(news.bundle(), ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/'))
tpl = tpl.replace('/*THEMES*/', themes.css()).replace('/*SCENES*/', json.dumps(themes.scenes(), ensure_ascii=False).replace('</', '<\\/'))
tpl = tpl.replace('/*INTRO*/', open(src('intro.css')).read().replace('/*SEAL*/', b64('seal.png', 'image/png')))
icon_inline = b64('icon.png', 'image/png')
def page(inline):
    t = tpl
    for m in MAPS:
        full = 'maps/' + MX[m]['file']
        t = t.replace('/*MAP_%s*/' % m.upper(), 'data:image/webp;base64,' + base64.b64encode(open(root(full), 'rb').read()).decode() if inline else full)
    info = {m.upper(): {'pre': None if inline else 'maps/' + MX[m]['pre'], 'w': MX[m]['w'], 'h': MX[m]['h']} for m in MAPS}
    assert t.count('/*MAPINFO*/{}') == 1
    t = t.replace('/*MAPINFO*/{}', json.dumps(info, separators=(',', ':')))
    return t.replace('/*ICON*/', icon_inline)
single = page(True).replace('<!--PWA-->', '')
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
h = page(False).replace('<!--PWA-->', '').replace('<link rel="apple-touch-icon" href="%s">' % icon_inline,
                   '<link rel="manifest" href="manifest.webmanifest"><link rel="apple-touch-icon" href="apple-touch-icon.png">')
h = h.replace('<link rel="icon" href="%s">' % icon_inline, '<link rel="icon" href="icon-192.png">')
assert 'manifest.webmanifest' in h
open(root('index.html'), 'w').write(h)

man = {"name": "Lin Express", "short_name": "Lin Express",
       "description": "Offline metro and train guide for China: Guangdong, Hong Kong and Macau built in, more cities to download",
       "id": "./", "start_url": "./", "scope": "./", "display": "standalone",
       "background_color": "#16181d", "theme_color": "#16181d",
       "icons": [{"src": "icon-192.png", "sizes": "192x192", "type": "image/png", "purpose": "any"},
                 {"src": "icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any"},
                 {"src": "icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"}]}
open(root('manifest.webmanifest'), 'w').write(json.dumps(man, indent=2))

# the list of updates as a file too: the version before reads it to say what is new (template.html, newer())
open(root('news.json'), 'w').write(json.dumps(news.load(), ensure_ascii=False, separators=(',', ':')))

# 4. Service worker; its version is a hash of the app files, so any change triggers an update on phones
files = ['index.html', 'news.json', 'manifest.webmanifest', 'icon-192.png', 'icon-512.png', 'apple-touch-icon.png'] + ['maps/' + MX[m]['pre'] for m in MAPS] + ['maps/' + MX[m]['file'] for m in MAPS]
ver = hashlib.sha256(b''.join(open(root(f), 'rb').read() for f in files)).hexdigest()[:10]
# the page knows its own version, so "Check for updates" compares what is on screen, not what is cached
assert h.count('__APPV__') == 1
open(root('index.html'), 'w').write(h.replace('__APPV__', ver))
open(src('build/lin-express.html'), 'w').write(single.replace('__APPV__', ver))
sw = '''// Lin Express offline cache. The version changes whenever the app changes.
const V='lin-express-%s';
const FILES=['./','./index.html','./news.json','./manifest.webmanifest','./icon-192.png','./icon-512.png','./apple-touch-icon.png',%s];
// the page and the small map previews first, so a first visit's Maps tab isn't waiting behind the full-size maps
const FULL=FILES.filter(u=>/\/maps\/.*\.webp$/.test(u)&&!/-pre\.webp$/.test(u));
self.addEventListener('install',e=>{e.waitUntil(caches.open(V).then(async c=>{const get=async u=>{
  const r=await fetch(u+'?v=%s',{cache:'reload'});if(!r.ok)throw new Error(u+' '+r.status);
  if(u==='./'||u==='./index.html'){if(!(await r.clone().text()).includes("APPV='%s'"))throw new Error('old copy of '+u)}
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
''' % (ver, ','.join("'./%s'" % f for f in files if f.startswith('maps/')), ver, ver)
open(root('sw.js'), 'w').write(sw)
print('built version', ver)
