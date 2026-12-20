"""Make lines from a list of station names (in order, e.g. from the line's Wikipedia article), placing each
station from OpenStreetMap: for lines whose OSM route lists too few stops, lists them out of order, or has none.

  python3 source/tools/named_line.py [CODE …]      (all cities in source/named_lines.json if none given)

source/named_lines.json (committed):  {CODE: {"bbox": [min_lon, min_lat, max_lon, max_lat],
    "lines": [{"id", "name", "zh", "kind", "color", "st": [zh or 'zh|older name in OSM', …], "loop"?: true, "note"?: "…", "en"?: {zh: English}}]}}
Positions: railway stops and stations with that name inside the box, asked once per city from the QLever
OpenStreetMap endpoint (no key) and cached in source/.cache/ql_CODE.json. When a name is found in more than one
place, the one nearest the previous station wins. Writes the lines into source/cities/CODE.osm.json (with the lines
of tools/osm_line.py), which region_lines.py loads; a city with no source/cities/CODE.json gets an empty one.
Data © OpenStreetMap contributors, ODbL.
"""
import json, math, os, re, sys, time, urllib.parse, urllib.request
T = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.join(T, '..'); CACHE = os.path.join(SRC, '.cache')
sys.path.insert(0, T)
import osm_line as OL

KM = lambda a, b: 111 * math.hypot(a[0] - b[0], (a[1] - b[1]) * math.cos(math.radians(a[0])))


def qlever(q):
    P = ('PREFIX osmkey: <https://www.openstreetmap.org/wiki/Key:> PREFIX geo: <http://www.opengis.net/ont/geosparql#> '
         'PREFIX geof: <http://www.opengis.net/def/function/geosparql/> ')
    req = urllib.request.Request('https://qlever.cs.uni-freiburg.de/api/osm-planet?' + urllib.parse.urlencode({'query': P + q}),
                                 headers={'Accept': 'application/sparql-results+json', 'User-Agent': 'lin-express-build/1.0'})
    for k in range(5):
        try: return json.load(urllib.request.urlopen(req, timeout=180))['results']['bindings']
        except urllib.error.HTTPError as e:
            if e.code != 429: raise
            time.sleep(20 * (k + 1))      # the endpoint allows 30 s of query time a minute
    raise SystemExit('QLever kept refusing (too many requests)')


def centre(wkt):
    xy = [tuple(map(float, p.split())) for p in re.findall(r'-?\d+\.?\d*\s+-?\d+\.?\d*', wkt)]
    return round(sum(p[1] for p in xy) / len(xy), 6), round(sum(p[0] for p in xy) / len(xy), 6)


def stops(code, bbox):
    f = os.path.join(CACHE, f'ql_{code}.json')
    if os.path.exists(f): return json.load(open(f))   # delete it to ask again
    x0, y0, x1, y1 = bbox
    box = f'FILTER(geof:longitude(?w) > {x0} && geof:longitude(?w) < {x1} && geof:latitude(?w) > {y0} && geof:latitude(?w) < {y1})'
    out = []
    for key, vals in (('railway', '"tram_stop" "station" "halt" "stop" "platform"'), ('public_transport', '"station" "stop_position" "platform"')):
        q = (f'SELECT ?x ?name ?en ?w WHERE {{ VALUES ?v {{ {vals} }} ?x osmkey:{key} ?v . ?x osmkey:name ?name . '
             f'?x geo:hasGeometry/geo:asWKT ?w . {box} OPTIONAL {{ ?x osmkey:name:en ?en }} }}')     # nodes (points) only
        for b in qlever(q):
            out.append(dict(name=b['name']['value'], en=b.get('en', {}).get('value'), ll=centre(b['w']['value']),
                            osm=b['x']['value'].rsplit('/', 2)[-2][0] + b['x']['value'].rsplit('/', 1)[1]))
        time.sleep(3)
    json.dump(out, open(f, 'w'), ensure_ascii=False)
    return out


def keys(name):
    z = re.sub(r'[（(].*?[）)]', '', name).strip()
    z = re.sub(r'(有轨电车|电车|云巴|空轨)?站$', '', z) if len(z) > 2 else z
    return {name.strip(), z, OL.clean(name)} - {''}


def place(code, spec):
    pts = stops(code, spec['bbox'])
    by = {}
    for p in pts:
        for k in keys(p['name']): by.setdefault(k, []).append(p)
    lines, miss = [], []
    for L in spec['lines']:
        st, prev = [], None
        for z in L['st']:
            z, *alt = z.split('|')       # '人民文化公园|通航大厦': show the first name, also look for the older one in OSM
            c = next((by[k] for k in [z, z + '站'] + alt + [a + '站' for a in alt] if by.get(k)), [])
            if not c: st.append(dict(zh=z, en=L.get('en', {}).get(z) or OL.en_name(z), ll=None)); continue
            best = min(c, key=lambda p: KM(p['ll'], prev) if prev else 0)
            near = [p['ll'] for p in c if KM(p['ll'], best['ll']) < 0.4]
            ll = [round(sum(p[0] for p in near) / len(near), 6), round(sum(p[1] for p in near) / len(near), 6)]
            en = L.get('en', {}).get(z) or (spec.get('osm_en') and next((p['en'] for p in c if p['en']), None)) or OL.en_name(z)
            st.append(dict(zh=z, en=en, ll=ll)); prev = ll
        for i, s in enumerate(st):      # a station OSM lacks: halfway between its neighbours (an estimate, reported below)
            if s['ll'] is None:
                a = next((t['ll'] for t in st[i - 1::-1] if t['ll']), None) if i else None
                j = next((k for k in range(i + 1, len(st)) if st[k]['ll']), None)
                if a and j is not None:
                    n = j - i + 1; b = st[j]['ll']
                    s['ll'] = [round(a[0] + (b[0] - a[0]) / n, 6), round(a[1] + (b[1] - a[1]) / n, 6)]
                    miss.append(f"{L['id']}: {s['zh']} (placed between its neighbours)")
                else: miss.append(f"{L['id']}: {s['zh']} (left out: at the end of the line)")
        st = [s for s in st if s['ll']]
        line = {k: L[k] for k in ('id', 'name', 'zh', 'kind', 'loop', 'note') if k in L}
        line['color'] = '#' + L.get('color', '888888').lstrip('#').lower(); line['st'] = st; line['src'] = 'named_lines.json'
        lines.append(line)
        hops = [f"{a['zh']}–{b['zh']} {KM(a['ll'], b['ll']):.1f} km" for a, b in zip(st, st[1:]) if KM(a['ll'], b['ll']) > 4]
        print(f"{code} {L['id']} {L['name']}: {len(st)}/{len(L['st'])} stations, "
              f"{sum(KM(a['ll'], b['ll']) for a, b in zip(st, st[1:])):.1f} km" + (f"; long hops: {', '.join(hops)}" if hops else ''))
    return lines, miss


def main():
    spec = json.load(open(os.path.join(SRC, 'named_lines.json')))
    codes = sys.argv[1:] or list(spec)
    bad = []
    for code in codes:
        lines, miss = place(code, spec[code]); bad += miss
        f = os.path.join(SRC, 'cities', f'{code}.osm.json')
        d = json.load(open(f)) if os.path.exists(f) else {'note': 'Lines made from OpenStreetMap by tools/osm_line.py and tools/named_line.py. © OpenStreetMap contributors, ODbL.', 'lines': []}
        ids = {l['id'] for l in lines}
        d['lines'] = [l for l in d['lines'] if l['id'] not in ids] + lines
        json.dump(d, open(f, 'w'), ensure_ascii=False, indent=1)
        cf = os.path.join(SRC, 'cities', f'{code}.json')
        if not os.path.exists(cf) and code not in ('GZ', 'SZ', 'FS', 'DG', 'HK', 'MO', 'WH'):
            json.dump({'code': code, 'note': 'All lines are in CODE.osm.json.'.replace('CODE', code), 'lines': []}, open(cf, 'w'), ensure_ascii=False, indent=1)
    if bad: print('Not found in OpenStreetMap (check the name, or add the OSM name after a |):\n  ' + '\n  '.join(bad))


if __name__ == '__main__':
    main()
