"""Split data_region.json into the built-in data and downloadable region packs.

  python3 source/tools/build_packs.py

Writes
  source/data_base.json      built into the app: Guangdong + Hong Kong + Macau, plus `packs`,
                             the index of everything downloadable (provinces, cities, sizes,
                             versions and the names people may search for)
  packs/<CITY>.json          one per city in pack_meta.CITIES (stations, lines, links, places,
                             exits and the city's settings)
  packs/CNR.json             train services between regions (pack_meta.RAIL)
  packs/maps/<file>          optional system maps named in pack_meta
Station ids are shared: a railway station used by a city pack and by CNR is in both, and the
app merges them by id.
"""
import hashlib, json, os, shutil, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pack_meta as PM

SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
ROOT = os.path.join(SRC, '..')
D = json.load(open(os.path.join(SRC, 'data_region.json')))
ST = {s['id']: s for s in D['stations']}

city_lines = {c: [l for l in D['lines'] if l['city'] == c] for c in PM.CITIES}
rail_lines = [l for l in D['lines'] if l['id'] in PM.RAIL['lines']]
pack_line_ids = {l['id'] for ls in city_lines.values() for l in ls} | {l['id'] for l in rail_lines}
base_lines = [l for l in D['lines'] if l['id'] not in pack_line_ids]
base_line_ids = {l['id'] for l in base_lines}
used_by_base = {i for l in base_lines for i in l['st']}

def in_base(s):
    return s['city'] not in PM.CITIES and (s['id'] in used_by_base or not s['id'].startswith('R:') or
                                           not any(x in pack_line_ids for x in s['lines']))

base_ids = {s['id'] for s in D['stations'] if in_base(s)}

def strip(s, keep):
    s = dict(s); s['lines'] = [x for x in s['lines'] if x in keep]; return s

def subset(ids, lines):
    lids = {l['id'] for l in lines}
    st = [strip(ST[i], lids) for i in ids]
    # links within the city or to built-in stations, and links to another city's pack (e.g. Shanghai Line 11
    # meeting Suzhou Line S1 at Huaqiao): those go in both packs, and the app uses them once both are downloaded
    links = [k for k in D['links'] if (k[0] in ids or k[1] in ids) and k[0] in ST and k[1] in ST]
    places = [p for p in D['places'] if p[2] in ids]
    exits = {i: D['exits'][i] for i in ids if i in D['exits']}
    return dict(stations=st, lines=lines, links=links, places=places, exits=exits)

os.makedirs(os.path.join(ROOT, 'packs', 'maps'), exist_ok=True)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from webp_maps import export, prune     # city maps are published as WebP + a small preview; the JPEG masters stay in source/maps
map_stems = []
index = dict(provinces={k: list(v) for k, v in PM.PROVINCES.items()}, cities={}, rail={}, names={},
             gaps=getattr(PM, 'GAPS', {}))   # known gaps, shown in the app (pack_meta.GAPS)

def write(pid, pack):
    body = json.dumps(pack, ensure_ascii=False, separators=(',', ':'), sort_keys=True)
    v = hashlib.sha256(body.encode()).hexdigest()[:8]
    pack = dict(pack, id=pid, v=v)
    out = json.dumps(pack, ensure_ascii=False, separators=(',', ':'))
    open(os.path.join(ROOT, 'packs', pid + '.json'), 'w').write(out)
    return v, round(len(out.encode()) / 1024)

def names(pack, meta):
    """'en~zh' entries people may search for (stations, places, the city itself), '|'-separated"""
    n = [meta['en'] + '~' + meta['zh']] if meta else []
    for s in pack['stations']:
        if s.get('kind') == 'rail': n.append(s['en'] + ' railway station~' + s['zh'] + '站'); continue
        n.append(s['en'] + '~' + s['zh'])
    for p in pack['places']: n.append(p[0] + '~' + p[1] + ('~' + p[3] if p[3] else ''))
    seen = []; [seen.append(x) for x in n if x and x not in seen]
    return '|'.join(seen)

for c, meta in PM.CITIES.items():
    ids = [s['id'] for s in D['stations'] if s['city'] == c]
    pack = subset(ids, city_lines[c])
    m = {k: v for k, v in meta.items() if k not in ('map', 'fix', 'source', 'bbox')}
    mx = None
    if meta.get('map'):
        map_stems.append(meta['map']['file'].rsplit('.', 1)[0])
        mx = export(os.path.join(SRC, 'maps', meta['map']['file']), os.path.join(ROOT, 'packs', 'maps'), map_stems[-1])
        # the map's hash is part of the pack, so the pack version changes whenever its map does
        m['map'] = dict(meta['map'], file=mx['file'], pre=mx['pre'], w=mx['w'], h=mx['h'], hash=mx['hash'])
    pack['meta'] = m
    v, kb = write(c, pack)
    index['cities'][c] = dict(en=meta['en'], zh=meta['zh'], prov=meta['prov'], v=v, kb=kb, n=len(ids),
                              lines=len(city_lines[c]), **({'mapkb': mx['kb'] + mx['prekb'], 'map': mx['file'], 'pre': mx['pre'],
                                                            'w': mx['w'], 'h': mx['h']} if mx else {}))
    index['names'][c] = names(pack, meta)
    print(f'{c}: {len(ids)} stations, {len(city_lines[c])} lines, {kb} KB')

for f in prune(os.path.join(ROOT, 'packs', 'maps'), map_stems): print('removed old map', f)   # renamed or dropped city maps

# cities where OpenStreetMap has exits for under 10% of stations: named on the What's missing page
_noex = [PM.CITIES[c]['en'] for c in PM.CITIES
         if sum(1 for s in D['stations'] if s['city'] == c and s['id'] in D['exits']) < 0.1 * max(1, sum(1 for s in D['stations'] if s['city'] == c and s.get('kind') != 'rail'))]
if _noex:
    index['gaps'] = dict(index['gaps'])
    index['gaps']['*'] = list(index['gaps'].get('*', [])) + [{'t': 'Station exits: not available yet for ' + ', '.join(sorted(_noex)) + '. Use the exit maps in the station (出口 Exit).',
                                                             'k': ['exit', 'exits', '出口']}]
# cities with under 5 places to search (Wikidata has few for small towns): named too, with the Amap tip
_city = lambda sid: next((s['city'] for s in [ST.get(sid)] if s), None)
_np = {}
for _p in D['places']: _np[_city(_p[2])] = _np.get(_city(_p[2]), 0) + 1
_few = [PM.CITIES[c]['en'] for c in PM.CITIES if _np.get(c, 0) < 5]
if _few:
    index['gaps'] = dict(index['gaps'])
    index['gaps']['*'] = list(index['gaps'].get('*', [])) + [{'t': 'Places to search: only a few so far for ' + ', '.join(sorted(_few)) +
                                                             '. Look a place up in Amap and plan to its nearest station.', 'k': ['place', 'places', 'amap']}]

rids = []
for l in rail_lines:
    for i in l['st']:
        if i not in base_ids and i not in rids: rids.append(i)
pack = subset(rids, rail_lines)
pack['links'] = [k for k in pack['links'] if k[0] in base_ids | set(rids) and k[1] in base_ids | set(rids) and
                 (k[3] == 'xfer' or not (ST[k[0]]['city'] in PM.CITIES or ST[k[1]]['city'] in PM.CITIES))]
pack['meta'] = dict(en=PM.RAIL['en'], zh=PM.RAIL['zh'], **({'pop': PM.RAIL['pop']} if PM.RAIL.get('pop') else {}))
v, kb = write(PM.RAIL['id'], pack)
index['names'][PM.RAIL['id']] = names(pack, None)     # so search offers the trains download for train-only towns
index['rail'][PM.RAIL['id']] = dict(en=PM.RAIL['en'], zh=PM.RAIL['zh'], note=PM.RAIL['note'], v=v, kb=kb,
                                    lines=[l['id'] for l in rail_lines],
                                    cities=sorted({ST[i]['city'] for l in rail_lines for i in l['st']}))
print(f"{PM.RAIL['id']}: {len(rids)} stations, {len(rail_lines)} services, {kb} KB")

base = dict(stations=[strip(ST[i], base_line_ids) for i in [s['id'] for s in D['stations']] if i in base_ids],
            lines=base_lines, cities=D['cities'],
            links=[k for k in D['links'] if k[0] in base_ids and k[1] in base_ids],
            places=[p for p in D['places'] if p[2] in base_ids],
            exits={i: e for i, e in D['exits'].items() if i in base_ids}, packs=index)
json.dump(base, open(os.path.join(SRC, 'data_base.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
print(f"built in: {len(base['stations'])} stations, {len(base_lines)} lines")
