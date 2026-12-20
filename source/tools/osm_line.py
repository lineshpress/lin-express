"""Make a line from an OpenStreetMap route, for lines Wikidata doesn't have (e.g. Shanghai's Songjiang trams).

  python3 source/tools/osm_line.py CODE REF --id LINE_ID --name "English name" [--zh 中文名] [--kind tram] [--color 0072ce]

Takes the longest route with that ref (or a name containing REF) from source/.cache/osm_routes.json,
names and places its stops from source/.cache/osm_CODE.json, and adds or replaces the line in
source/cities/CODE.osm.json (committed). region_lines.py loads that file with the city's Wikidata lines,
so the fixes in pack_meta apply to these lines too. A route that ends where it starts becomes a loop.
Data © OpenStreetMap contributors, ODbL.
"""
import argparse, json, math, os, re
from pypinyin import lazy_pinyin

SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); CACHE = os.path.join(SRC, '.cache')
DIR = {'东': 'East', '西': 'West', '南': 'South', '北': 'North'}
SUF = [('国际机场', 'International Airport'), ('火车站', 'Railway Station'), ('高铁站', 'Railway Station'), ('客运站', 'Bus Station'),
       ('机场', 'Airport'), ('客运中心', 'Bus Center'), ('会展中心', 'Expo Center'), ('文化中心', 'Cultural Center'), ('体育馆', 'Gymnasium'), ('中心', 'Center'), ('新村', 'Xincun'), ('公路', 'Highway'), ('大道', 'Avenue'), ('广场', 'Square'), ('公园', 'Park'), ('湿地', 'Wetland'),
       ('体育中心', 'Sports Center'), ('大学', 'University'), ('路', 'Road'), ('道', 'Road'), ('街', 'Street'), ('站', '')]


def py(z): return ''.join(lazy_pinyin(z)).capitalize()


def _word(p):
    m = re.fullmatch(r'(.+?)(?:火车|高铁)?([东南西北])站', p) if re.search(r'(火车|高铁)[东南西北]站$', p) else None
    if m: return f'{py(m[1])} {DIR[m[2]]} Railway Station'
    suf = next(((z, e) for z, e in SUF if p.endswith(z) and len(p) > len(z)), ('', ''))
    base = p[:len(p) - len(suf[0])]
    d = DIR.get(base[-1]) if len(base) > 1 else None
    if d and not suf[1]: return _word(base[:-1]) + ' ' + d
    return ' '.join([py(base[:-1]) if d else py(base)] + ([d] if d else []) + ([suf[1]] if suf[1] else []))


def en_name(zh):
    """荣乐路西林北路 -> 'Rongle Road / Xilin North Road'; 泰晤士小镇北 -> 'Taiwushixiaozhen North'; 萧山国际机场 -> 'Xiaoshan International Airport'."""
    return ' / '.join(_word(p) for p in re.findall(r'.+?(?:火车站|公路|大道|路|街)|.+$', zh))


def plen(st):
    c = [(sum(p[0] for p in s['pts']) / len(s['pts']), sum(p[1] for p in s['pts']) / len(s['pts'])) for s in st]
    return sum(math.hypot(a[0] - b[0], (a[1] - b[1]) * 0.85) for a, b in zip(c, c[1:])) * 111


def main():
    a = argparse.ArgumentParser(); a.add_argument('code'); a.add_argument('ref')
    a.add_argument('--id', required=True); a.add_argument('--name', required=True); a.add_argument('--zh', default='')
    a.add_argument('--kind'); a.add_argument('--color')
    o = a.parse_args()
    ext = json.load(open(os.path.join(CACHE, f'osm_{o.code}.json')))
    by = {}
    for s in ext:
        if s.get('osm') and s.get('name'): by[s['osm']] = s
    routes = [r for r in json.load(open(os.path.join(CACHE, 'osm_routes.json')))['routes']
              if r['tags'].get('ref') == o.ref or o.ref in r['tags'].get('name', '')]
    best, seq = None, []
    for r in routes:
        st = []
        for t, i, role in r['members']:
            s = by.get(f'{t}{i}')
            if t in 'nw' and (role.startswith('stop') or role.startswith('platform')) and s:
                z = re.sub(r'[（(].*?[）)]', '', s['name']).strip()
                if not st or st[-1]['zh'] != z: st.append({'zh': z, 'pts': []})
                st[-1]['pts'].append((s['lat'], s['lon']))
        if len(st) > len(seq) or (len(st) == len(seq) and plen(st) < plen(seq)): best, seq = r, st   # scrambled member lists are longer
    if not best: raise SystemExit(f'no OSM route {o.ref!r} with named stops in {o.code}')
    loop = len(seq) > 3 and seq[0]['zh'] == seq[-1]['zh']
    if loop: seq = seq[:-1]
    line = dict(id=o.id, name=o.name, zh=o.zh or best['tags'].get('name', '').split('：')[0].split(':')[0],
                color='#' + (o.color or best['tags'].get('colour', '#888888')).lstrip('#').lower(), osm=best['id'],
                st=[dict(zh=s['zh'], en=en_name(s['zh']), ll=[round(sum(p[0] for p in s['pts']) / len(s['pts']), 6),
                                                             round(sum(p[1] for p in s['pts']) / len(s['pts']), 6)]) for s in seq])
    if loop: line['loop'] = True
    if o.kind: line['kind'] = o.kind
    f = os.path.join(SRC, 'cities', f'{o.code}.osm.json')
    d = json.load(open(f)) if os.path.exists(f) else {'note': 'Lines made from OpenStreetMap routes by tools/osm_line.py. © OpenStreetMap contributors, ODbL.', 'lines': []}
    d['lines'] = [l for l in d['lines'] if l['id'] != o.id] + [line]
    json.dump(d, open(f, 'w'), ensure_ascii=False, indent=1)
    print(f'{o.id} {o.name}: {len(line["st"])} stations, {plen(seq):.1f} km'
          + ''.join(f'\n  long hop {a["zh"]} – {b["zh"]}' for a, b in zip(line['st'], line['st'][1:])
                    if math.hypot(a['ll'][0] - b['ll'][0], (a['ll'][1] - b['ll'][1]) * 0.85) * 111 > 4))
    print(f'{o.id} {o.name}: {len(line["st"])} stations{" (loop)" if loop else ""} from OSM route {best["id"]} “{best["tags"].get("name")}” -> cities/{o.code}.osm.json')
    print('  ' + ' · '.join(f'{s["zh"]} {s["en"]}' for s in line['st'][:6]) + ' …')


if __name__ == '__main__':
    main()
