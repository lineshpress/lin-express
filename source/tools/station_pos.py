"""Where every metro and tram station really is, from the stops of its own line in OpenStreetMap (and the train stations, by name).

  python3 source/tools/station_pos.py          -> writes source/coords_true.json {station: {line: [lat, lon]}}
  python3 source/tools/station_pos.py --check  compares the built data (source/data_region.json) with that file; exits 1 when a
                                               station is more than 350 m from where its line stops, or two stations of a line share a spot

Why: many positions in Wikipedia and Wikidata were read off Chinese maps. Those are shifted on purpose (Amap about 600 m, Baidu
about 1.2 km), while a phone's location is not, so "nearest station" named the wrong one. Others were plain mistakes (a station
with its neighbour's position). build_region.py takes the position from this file when the other source is more than 200 m off.

Needs source/.cache/osm_CODE.json (osm_extract.py) and osm_routes.json (osm_routes.py), both downloaded by the monthly check.
A stop is matched by its line first, then by its name, because two stations of a city can share a name.
"""
import collections, glob, json, math, os, re, sys
T = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.join(T, '..'); CACHE = os.path.join(SRC, '.cache')
OUT = os.path.join(SRC, 'coords_true.json')
sys.path.insert(0, T)
FAR, SAME = .35, .06     # km
NOT = {'NB:奥体中心'}      # all its entrances are 400 m from where OpenStreetMap's Line 4 stops: the other source is right


def hav(a, b):
    p = math.radians
    x = math.sin(p(b[0] - a[0]) / 2) ** 2 + math.cos(p(a[0])) * math.cos(p(b[0])) * math.sin(p(b[1] - a[1]) / 2) ** 2
    return 12742 * math.asin(x ** .5)


def simple():
    t = open(os.path.join(SRC, 'lang', 't2s.txt'), encoding='utf-8').read().split('\n', 1)[1].replace('\n', '')
    return {ord(a): b for a, b in zip(t[::2], t[1::2])}


S = simple()
def norm(n):
    n = re.sub(r'[（(].*?[)）]', '', (n or '').translate(S)); n = re.sub(r'[\s·•・\-–—]+', ' ', n).strip()
    m = re.match(r'^[^A-Za-z]*[\u3400-\u9fff\U00020000-\U0003ffff][^A-Za-z]*', n); n = (m[0] if m else n).replace(' ', '')
    n = re.sub(r'(地铁站|轻轨站|有轨电车站)$', '', n)
    return n[:-1] if n.endswith('站') and len(n) > 2 else n


def mean(ps): return [round(sum(p[0] for p in ps) / len(ps), 6), round(sum(p[1] for p in ps) / len(ps), 6)]


def region(): return json.load(open(os.path.join(SRC, 'data_region.json')))


def write():
    D = region(); ST = {s['id']: s for s in D['stations']}
    ext, byname, trains = {}, collections.defaultdict(list), collections.defaultdict(list)
    for f in glob.glob(os.path.join(CACHE, 'osm_*.json')):
        d = json.load(open(f))
        if not isinstance(d, list): continue
        for x in d:
            if isinstance(x, dict) and x.get('name') and x.get('osm') and x['osm'] not in ext:
                ext[x['osm']] = x
                if x['class'] in ('subway_station', 'railway_station'): (byname if x['class'][0] == 's' else trains)[norm(x['name'])].append([x['lat'], x['lon']])
    routes = []
    for r in json.load(open(os.path.join(CACHE, 'osm_routes.json')))['routes']:
        if r['tags'].get('route') not in ('subway', 'light_rail', 'monorail', 'tram', 'train'): continue
        pts = collections.defaultdict(list)
        for t, i, role in r['members']:
            x = ext.get(f'{t}{i}')
            if x and x['class'] != 'platform': pts[norm(x['name'])].append([x['lat'], x['lon']])
        if not pts:
            for t, i, role in r['members']:
                x = ext.get(f'{t}{i}')
                if x: pts[norm(x['name'])].append([x['lat'], x['lon']])
        if len(pts) >= 3: routes.append(pts)
    out, none = collections.defaultdict(dict), []
    for l in D['lines']:
        if l['kind'] == 'rail' or l['id'] == 'MOCITY': continue
        names = {norm(ST[i]['zh']): i for i in l['st']}; at = [ST[i]['ll'] for i in l['st'] if ST[i].get('ll')]
        mid = mean(at); found = []
        for pts in routes:
            both = [n for n in names if n in pts]
            if len(both) < 3 or hav(mid, pts[both[0]][0]) > 120: continue
            found.append((len(both) / len(names) * (len(both) / len(pts)), len(both), pts))
        if not found: none.append(l['id']); continue
        top = max(f[0] for f in found); got = collections.defaultdict(list)
        for sc, n, pts in found:
            if sc >= .5 * top and sc >= .15:
                for z, i in names.items(): got[i] += pts.get(z, [])
        for i, ps in got.items():
            if ps: out[i][l['id']] = mean([p for p in ps if hav(p, ps[0]) < 1])
    # a station its own route in OpenStreetMap lacks (a new one): the station mark of that name, if it lies by the neighbours
    left, placed = [], {(i, l) for i, v in out.items() for l in v}
    for l in D['lines']:
        if l['kind'] == 'rail' or l['id'] == 'MOCITY': continue
        for k, i in enumerate(l['st']):
            if l['id'] in out.get(i, {}): continue
            own = [(abs(j - k), out[x][l['id']]) for j, x in enumerate(l['st']) if (x, l['id']) in placed]
            near = [min(o) for o in ([o for o in own if o], ) if o]
            c = [p for p in byname.get(norm(ST[i]['zh']), []) if (hav(p, near[0][1]) < 6 + 2 * near[0][0] if near else hav(p, ST[i]['ll']) < 5)]
            if c and max(hav(c[0], q) for q in c) < 1: out[i][l['id']] = mean(c)
            else: left.append((l['id'], i))
    for i, s in ST.items():
        c = [p for p in trains.get(norm(s['zh']), []) if hav(p, s['ll']) < 10] if i.startswith('R:') and s.get('ll') else []
        if c and max(hav(c[0], q) for q in c) < 1: out[i]['rail'] = mean(c)
    for i in NOT: out.pop(i, None)
    out = {k: dict(sorted(v.items())) for k, v in sorted(out.items()) if v}
    open(OUT, 'w').write('{\n' + ',\n'.join(json.dumps(k, ensure_ascii=False) + ': ' + json.dumps(v) for k, v in out.items()) + '\n}\n')
    print(f'{len(out)} stations placed -> source/coords_true.json; lines not found: {" ".join(none) or "none"}; stations not found: {len(left)}')
    if '-v' in sys.argv: print(*left)


def check(D, true):
    """problems a traveller would meet: [text, …]"""
    ST = {s['id']: s for s in D['stations']}; bad = []
    for i, v in true.items():
        s = ST.get(i)
        if not s: continue
        d = min((hav(s['ll'], p), l) for l, p in v.items())
        if d[0] > FAR: bad.append(f'{i} is {d[0]:.1f} km from where {d[1]} stops')
    for l in D['lines']:
        st = [ST[i] for i in l['st']]
        for k, a in enumerate(st):
            if l['id'] not in a['lines']: bad.append(f"{l['id']} runs through {a['id']}, which does not know it")
            for b in st[k + 1:]:
                if a['id'] != b['id'] and hav(a['ll'], b['ll']) < SAME: bad.append(f"{l['id']}: {a['zh']} and {b['zh']} are on the same spot")
        en = collections.Counter(s['en'] for s in st)
        for a in st:
            if en[a['en']] > 1: bad.append(f"{l['id']}: two stations called {a['en']} ({a['zh']})")
    return bad


if __name__ == '__main__':
    if '--check' in sys.argv:
        b = check(region(), json.load(open(OUT)))
        print('\n'.join(b) or 'positions ok'); sys.exit(bool(b))
    write()
