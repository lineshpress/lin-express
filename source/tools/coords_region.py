"""Fetch station coordinates for the Guangdong-wide lines (region_lines.py) from Wikipedia
station articles, one raw page at a time. Cache: coords_cache_region.json {title: [lat, lon] | None}."""
import json, os, re, sys, time, urllib.request, urllib.parse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import region_lines as RL
B = RL.B
F = B + 'coords_cache_region.json'
cache = json.load(open(F)) if os.path.exists(F) else {}
UA = {"User-Agent": "metro-data-script/1.0 (offline transit guide)"}
def get(title):
    for hop in range(3):
        url = "https://en.wikipedia.org/w/index.php?" + urllib.parse.urlencode({"title": title, "action": "raw"})
        txt = None
        for a in range(5):
            time.sleep(1.3 + a * 20)
            try:
                txt = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30).read().decode(); break
            except Exception as e:
                if '404' in str(e): return None
                print('retry', title, e, flush=True)
        if txt is None: return None
        m = re.match(r"#REDIRECT\s*\[\[([^\]#]+)", txt, re.I)
        if m: title = m.group(1); continue
        return txt
def parse_coord(txt):
    for m in re.finditer(r"\{\{\s*[Cc]oord\s*\|([^}]*)\}\}", txt):
        parts = [p.strip() for p in m.group(1).split('|') if '=' not in p]
        try:
            idx = [i for i, p in enumerate(parts) if p in ('N', 'S', 'E', 'W')]
            if len(idx) >= 2:
                a = parts[:idx[0]]; b = parts[idx[0] + 1:idx[1]]
                f = lambda xs: sum(float(x) / 60 ** i for i, x in enumerate(xs))
                return [f(a) * (1 if parts[idx[0]] == 'N' else -1), f(b) * (1 if parts[idx[1]] == 'E' else -1)]
            return [float(parts[0]), float(parts[1])]
        except Exception: continue
    m = re.search(r"\|\s*latitude\s*=\s*([\d.]+).*?\|\s*longitude\s*=\s*([\d.]+)", txt, re.S)
    if m: return [float(m.group(1)), float(m.group(2))]
    return None
def ok(c): return c and ((20.0 < c[0] < 25.6 and 109.5 < c[1] < 117.5) or (25.0 < c[0] < 31.8 and 111.0 < c[1] < 115.8))
def candidates():
    out = []
    for l in RL.METRO:
        if l['city'] not in RL.SYSTEM: continue          # cities from Wikidata carry their own positions
        sysn = RL.SYSTEM[l['city']]
        for s in l['st']:
            en = s['en']
            opts = ([s['art']] if s.get('art') else []) + [f'{en} station', f'{en} station ({sysn})', f'{en} railway station']
            if l['city'] == 'HK': opts += [f'{en} station (MTR)']
            if l['city'] == 'WH': opts += [f'{en} station (Wuhan Metro)', f'{en} station (Wuhan)']
            if l['city'] == 'MO': opts += [f'{en} station (Macau LRT)', f'{en} station (Macau)']
            out.append((l['city'] + ':' + s['zh'], opts))
    for z, r in RL.R.items():
        out.append(('R:' + z, [r['title'], f"{r['en']} railway station", f"{r['en']} station", f"{r['en']} railway station (Guangdong)"]))
    return out
def lookup(opts):
    for o in opts:
        if ok(cache.get(o)): return cache[o]
    return None
if __name__ == '__main__':
    todo = candidates()
    n = 0
    for key, opts in todo:
        if lookup(opts): continue
        for o in dict.fromkeys(opts):
            if o in cache: continue
            txt = get(o); c = parse_coord(txt) if txt else None
            cache[o] = c; n += 1
            json.dump(cache, open(F, 'w'), ensure_ascii=False)
            if ok(c): break
        print(key, '->', lookup(opts), flush=True)
    print('done, fetched', n)
