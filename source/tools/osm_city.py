"""Make a city's lines from OpenStreetMap alone, when Wikidata can't be reached or lacks the city.

  python3 source/tools/osm_city.py CODE [--out FILE]   -> source/cities/CODE.json  (same shape as city_wikidata.py's)

Needs source/.cache/osm_routes.json (tools/osm_routes.py). Fetches the stop extract for the area around
the city (tools/osm_extract.py) if it isn't cached. Each metro, light-rail, monorail or tram route whose
stops lie nearest this city is grouped by its line number; every service of a line (both directions,
branch services) adds its stop-to-stop links, and the same ordering as city_wikidata.py finds the main
line, branches and loops. Express services are left out when the line has an all-stops service.
Names: Chinese from OSM, English from OSM's name:en (via Overture), else pinyin.

OSM usually maps only stations that are open, but check the report and compare with the official map;
when Wikidata answers again, city_wikidata.py + osm_check.py give a second opinion.
Data © OpenStreetMap contributors, ODbL.
"""
import datetime, json, math, os, re, subprocess, sys
T = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.join(T, '..'); CACHE = os.path.join(SRC, '.cache')
sys.path.insert(0, T)
_argv, sys.argv = sys.argv, sys.argv[:1]
import city_wikidata as W, osm_line as OL
sys.argv = _argv

# approximate city centres: which city a route belongs to, and where to fetch stops
CENTRE = {
    'BJ': (39.90, 116.40), 'SH': (31.23, 121.47), 'TJ': (39.13, 117.20), 'CQ': (29.56, 106.55), 'WH': (30.59, 114.30),
    'CD': (30.66, 104.07), 'HGH': (30.27, 120.16), 'NB': (29.87, 121.55), 'WZ': (28.00, 120.67), 'SX': (30.00, 120.58),
    'JH': (29.08, 119.65), 'TZ': (28.66, 121.42), 'NJ': (32.06, 118.79), 'SUZ': (31.30, 120.62), 'WX': (31.57, 120.30),
    'CHZ': (31.81, 119.97), 'XZ': (34.26, 117.19), 'NT': (32.00, 120.86), 'XA': (34.27, 108.94), 'CS': (28.20, 112.97),
    'ZZ': (34.75, 113.65), 'LY': (34.62, 112.45), 'QD': (36.07, 120.38), 'JN': (36.65, 117.12), 'SY': (41.80, 123.43),
    'DL': (38.91, 121.60), 'KM': (25.04, 102.71), 'HRB': (45.80, 126.53), 'CC': (43.88, 125.32), 'XM': (24.48, 118.09),
    'FZ': (26.07, 119.30), 'NN': (22.82, 108.32), 'GY': (26.65, 106.63), 'HF': (31.82, 117.23), 'WHU': (31.35, 118.43),
    'NC': (28.68, 115.86), 'SJZ': (38.04, 114.51), 'TY': (37.87, 112.55), 'LZ': (36.06, 103.83), 'URC': (43.83, 87.62),
    'HET': (40.84, 111.75),
    'HS': (30.20, 115.04), 'SYA': (18.25, 109.51), 'TS': (34.58, 105.72), 'WYS': (27.56, 118.03), 'HUA': (33.55, 119.03), 'JIX': (30.75, 120.76),
    # cities with metros elsewhere in the data (Guangdong, Hong Kong, Macau), so their routes aren't claimed
    'GZ': (23.13, 113.26), 'SZ': (22.54, 114.06), 'FS': (23.02, 113.12), 'DG': (23.02, 113.75), 'HK': (22.32, 114.17),
    'MO': (22.19, 113.54), 'ZH': (22.27, 113.58),
}
KM = lambda a, b: 111 * math.hypot(a[0] - b[0], (a[1] - b[1]) * math.cos(math.radians(a[0])))
EXPRESS = re.compile(r'快车|直快|大站|快速|特快|贯通')    # express services ('快线' is part of some lines' names)
CN = dict(zip('一二三四五六七八九', '123456789'))


def line_num(s):
    """'4号线' '四号线' 'S1' 'Line 14' '高新有轨电车1号线' -> '4' '4' 'S1' '14' '1'; '' if none."""
    s = re.sub(r'十([一二三四五六七八九]?)', lambda m: '1' + (CN.get(m[1], '0')), s)
    s = re.sub('[一二三四五六七八九]', lambda m: CN[m[0]], s)
    m = re.search(r'(?:^|Line\s*|线|电车)\s*([A-Za-z]?\d+[A-Za-z]?)\s*(?:号线|线|$)', s) or re.fullmatch(r'([A-Za-z]?\d+[A-Za-z]?)', s.strip())
    return m[1].upper() if m else ''


def zh_of(raw):
    z = re.sub(r'[（(].*?[）)]', '', raw).strip()
    z = re.sub(r'\s*([A-Za-z0-9]+|[一二三四五六七八九十]+)?号?(站台|月台)$', '', z).strip()
    return W.simp(z if re.search(r'(火车|客运|汽车|高铁|[东南西北客])站$', z) or len(z) <= 2 else re.sub(r'站$', '', z))


def main():
    code = sys.argv[1]; c0 = CENTRE[code]
    out_f = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else os.path.join(SRC, 'cities', code + '.json')
    ext_f = os.path.join(CACHE, f'osm_{code}.json')
    if not os.path.exists(ext_f) or not any('en' in s for s in json.load(open(ext_f))[:2000]):
        box = [c0[1] - 1.1, c0[0] - 0.9, c0[1] + 1.1, c0[0] + 0.9]
        subprocess.run([sys.executable, os.path.join(T, 'osm_extract.py'), code, *map(str, box)], check=True)
    ext = {s['osm']: s for s in json.load(open(ext_f)) if s.get('osm') and s.get('name')}
    data = json.load(open(os.path.join(CACHE, 'osm_routes.json')))
    groups = {}
    for r in data['routes']:
        tg = r['tags']
        if tg.get('route') not in ('subway', 'light_rail', 'monorail', 'tram'): continue
        stops = [m for m in r['members'] if m[0] in 'nw' and (m[2].startswith('stop') or m[2].startswith('platform'))]
        if not stops:   # old-style route: stops are untagged node members
            stops = [m for m in r['members'] if m[0] == 'n' and ext.get(f'n{m[1]}', {}).get('class') in ('station', 'subway_station', 'tram_stop', 'stop_position', 'platform', 'halt')]
        hit = [ext[f'{t}{i}'] for t, i, _ in stops if f'{t}{i}' in ext]
        need = max(sum(m[2].startswith('stop') for m in stops), sum(m[2].startswith('platform') for m in stops), 2)
        if len(hit) < 2 or len(hit) < 0.6 * need: continue
        mid = (sum(s['lat'] for s in hit) / len(hit), sum(s['lon'] for s in hit) / len(hit))
        if min(CENTRE, key=lambda k: KM(CENTRE[k], mid)) != code or KM(c0, mid) > 90: continue
        seq = []
        for s in hit:
            z = zh_of(s['name'])
            if z.isdigit(): continue
            if len(z) == 2 and z == (tg.get('network') or '')[:2]: z += '站'    # 南京站, not 南京
            if not seq or seq[-1]['zh'] != z: seq.append({'zh': z, 'pts': [], 'en': None})
            seq[-1]['pts'].append((s['lat'], s['lon']))
            if s.get('en') and s['class'] in ('subway_station', 'station', 'stop_position', 'platform', 'tram_stop'): seq[-1]['en'] = seq[-1]['en'] or s['en']
        name = tg.get('name', '')
        kind = 'tram' if tg.get('route') == 'tram' or '有轨电车' in name + tg.get('network', '') else tg.get('route')
        key = (kind, tg.get('ref') or re.split(r'[:：]', name)[0].strip())
        groups.setdefault(key, []).append(dict(id=r['id'], tags=tg, name=name, seq=seq))
    votes = {}   # one English name per station across the city: the most common OSM one, else pinyin
    for rs in groups.values():
        for r in rs:
            for s in r['seq']:
                e = re.sub(r'\s*\(.*?\)\s*', ' ', s['en'] or '').strip()
                e = re.sub(r'(?<!Railway)(?<!Bus) Station$', '', e)
                syl = W.lazy_pinyin(s['zh'][:1])[0].lower()
                if e and e.isascii() and (syl in e.lower() or re.search(r'Univ|Hosp|Airport|Park|Cent|Museum|Square|Station|Stadium|Expo|Campus|District|Zone|Street|Road|Lake|Bridge|Tower|Gate|Temple|Palace', e)): votes.setdefault(s['zh'], {}); votes[s['zh']][e] = votes[s['zh']].get(e, 0) + 1
    en = {z: max(sorted(v), key=v.get) for z, v in votes.items()}
    cat = json.load(open(os.path.join(SRC, 'cities', 'catalog.json'))).get(code, {})
    city_en = (cat.get('label') or '').split(' ')[0]
    for z, e in en.items():   # 火车东站 'East Railway Station' -> 'Hangzhou East Railway Station'
        if re.fullmatch(r'(East|West|South|North) Railway Station', e) and city_en: en[z] = f'{city_en} {e}'
    out, report, taken = [], [], set()
    sysname = {'zh': '', 'en': ''}
    for key in [k for k, rs in groups.items() if all(EXPRESS.search(k[1] + r['name']) for r in rs)]:
        mine = {s['zh'] for r in groups[key] for s in r['seq']}
        others = {s['zh'] for k, rs in groups.items() if k != key for r in rs for s in r['seq']}
        if mine <= others: report.append(f'{key[1]}: left out (an express service over other lines)'); del groups[key]
    for (kind, ref), rs in sorted(groups.items(), key=lambda kv: (kv[0][0] == 'tram', int(re.sub(r'\D', '', line_num(kv[0][1])) or 999), kv[0][1])):
        allstop = [r for r in rs if not EXPRESS.search(r['name'])]
        if allstop and len(allstop) < len(rs): report.append(f'{ref}: left out express services ' + ', '.join(sorted({r["name"] for r in rs if EXPRESS.search(r["name"])})))
        rs = allstop or rs
        adj, pts = {}, {}
        for r in rs:
            for a, b in zip(r['seq'], r['seq'][1:]):
                adj.setdefault(a['zh'], set()).add(b['zh']); adj.setdefault(b['zh'], set()).add(a['zh'])
            for s in r['seq']:
                pts.setdefault(s['zh'], []).extend(s['pts'])
        ll = {z: [round(sum(p[0] for p in v) / len(v), 6), round(sum(p[1] for p in v) / len(v), 6)] for z, v in pts.items()}
        loop_named = any(r['seq'] and r['seq'][0]['zh'] == r['seq'][-1]['zh'] for r in rs)
        paths, loop, gaps = W.order(list(ll), adj, ll)
        tg = rs[0]['tags']
        zhn = re.split(r'[:：]|\s+\S+\s*(?:→|->|-->)', rs[0]['name'])[0].strip()
        sysz = (tg.get('network') or '').strip()
        if sysz and not sysname['zh']: sysname['zh'] = sysz
        if kind == 'tram':
            zhs = W.simp(zhn[2:] if sysz[:2] and zhn.startswith(sysz[:2]) and len(zhn) > 6 else zhn)
        else:
            zhs = W.simp(re.sub(r'^.*?(地铁|轨道交通)\s*', '', zhn) or zhn)
        num = line_num(ref) or line_num(zhs)
        if num: zhs = re.sub(r'^.*?号线', f'{num}号线', zhs) if kind != 'tram' and '号线' in zhs else (zhs if kind == 'tram' else f'{num}号线')
        en_line = (f'Line {num}' if num else (re.split(r'[:：]', tg.get('name:en', ''))[0].strip() or OL.en_name(zhs)))
        if kind == 'tram': en_line = f'Tram {num}' if num else OL.en_name(re.sub('有轨电车.*', '', zhs)) + ' Tram'
        lid = code + ('T' if kind == 'tram' else '') + (re.sub(r'[^A-Z0-9]', '', num) if num else ''.join(w[0] for w in W.lazy_pinyin(re.sub('有轨电车', '', zhs)) if w).upper()[:4])
        while lid in taken: lid += 'X'
        taken.add(lid)
        color = '#' + (tg.get('colour') or '#888888').lstrip('#').lower()
        if not re.fullmatch(r'#[0-9a-f]{6}', color): color = '#888888'
        for k, p in enumerate(paths):
            st = [dict(zh=z, en=(en.get(z) or OL.en_name(z)), ll=ll[z]) for z in p]
            item = dict(id=lid if k == 0 else lid + 'B' * k, name=en_line if k == 0 else f'{en_line} (branch to {st[-1]["en"]})',
                        zh=zhs, color=color, osm=[r['id'] for r in rs], st=st)
            if loop or (loop_named and k == 0 and len(paths) == 1 and len(p) > 3): item['loop'] = True
            if kind == 'tram': item['kind'] = 'tram'
            if k: item['note'] = f'Some {en_line} trains run to {st[-1]["en"]} ({st[-1]["zh"]}), others along the main line: check the 往 sign.'
            out.append(item)
            hops = [(a['zh'], b['zh'], KM(a['ll'], b['ll'])) for a, b in zip(st, st[1:])]
            for a, b, d in hops:
                if d > 7: report.append(f'{en_line}: long hop {a} – {b} {d:.1f} km')
            report.append(f'{item["id"]} {item["name"]} ({zhs}): {len(st)} stations{" (loop)" if item.get("loop") else ""}, {sum(h[2] for h in hops):.1f} km')
        if gaps: report.append(f'  CHECK {en_line}: placed by position near ' + ', '.join(gaps))
    res = dict(code=code, system=None, source='osm:' + data.get('source', ''), system_en=cat.get('label', ''), system_zh=sysname['zh'],
               fetched=datetime.date.today().isoformat(), lines=out, report=report)
    json.dump(res, open(out_f, 'w'), ensure_ascii=False, indent=1)
    print('\n'.join(report))
    print(f'{len(out)} lines, {len({s["zh"] for l in out for s in l["st"]})} stations -> {out_f}')


if __name__ == '__main__':
    main()
