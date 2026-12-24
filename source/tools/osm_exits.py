"""Station exits for the downloadable cities, from OpenStreetMap entrances.

  python3 source/tools/osm_exits.py              download entrances (QLever) and nearby street names (Overture), then write
  python3 source/tools/osm_exits.py --cached     write from the saved downloads in source/.cache
  python3 source/tools/osm_exits.py --fetch-only download only (the monthly update check uses this)
  python3 source/tools/osm_exits.py --new-streets  street names only for entrances not looked up yet, then write
  python3 source/tools/osm_exits.py --entrances    entrances again (step-free tags), street names from the cache, then write

-> source/exits_osm.json  {station id: [[letter, side, street_zh, street_py, lat, lon], …]}
   for every station with at least 2 lettered exits, built-in cities included. build_region.py turns each into an exit
   line "south-east · 南大街 Nan Dajie"; the lists from Wikipedia (exits_cache.json: Hong Kong, some in Guangdong) win over these.
-> source/exits_step.json  {station id: {letter: 1 step-free | 0 steps only}}, from the entrances' own tags. A letter with several
   entrances is step-free when one of them is. Not rewritten from an old download without those tags.

Entrances: railway=subway_entrance nodes; the exit letter comes from ref, or from the name ("咸宁路-C口").
Streets: the nearest named road within 80 m of the entrance (Overture's monthly copy of OpenStreetMap roads).
Data © OpenStreetMap contributors, ODbL.
"""
import json, math, os, re, struct, sys, time, urllib.parse, urllib.request
from pypinyin import lazy_pinyin

T = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, T)
SRC = os.path.join(T, '..'); CACHE = os.path.join(SRC, '.cache')
STEP = os.path.join(SRC, 'exits_step.json')   # {station id: {letter: 1 step-free | 0 steps only}}
ENT = os.path.join(CACHE, 'osm_entrances.tsv'); STREETS = os.path.join(CACHE, 'osm_streets.json')
OUT = os.path.join(SRC, 'exits_osm.json')
UA = 'metro-data-script/1.0 (offline transit guide)'
NEAR, NAMED, STREET_M = 350, 600, 80        # metres: entrance to station; to a station it is named for; to a street


def metres(a, b):
    k = 111000
    return math.hypot((a[0] - b[0]) * k, (a[1] - b[1]) * k * math.cos(math.radians(a[0])))


def exit_letter(ref, name):
    """'A', 'C2', '1' from an entrance's ref or name; None when there is no usable letter or number"""
    s = (ref or '').strip()
    if s:
        s = re.sub(r'(?i)\b(exit|gate|entrance|no)\b\.?|出入口|出口|入口|口|号|號|#', '', s).strip()
        s = s.upper().replace(' ', '')
        return s if re.fullmatch(r'[A-Z]?\d{0,2}[A-Z]?', s) and s else None
    n = (name or '').strip()
    if re.fullmatch(r'(?i)(exit\s*)?[A-Z]?\d{0,2}[A-Z]?', n) and re.search(r'(?i)[A-Z0-9]$', n) and not re.fullmatch(r'(?i)exit', n):
        return exit_letter(n, '')          # the name is just the letter: 'B1', '2', 'Exit C'
    m = re.search(r'(?<![A-Za-z])([A-Za-z]\d{0,2})\s*(?:出入口|出口|入口|口)', n) or re.search(r'#\s*(\d{1,2})$', n) \
        or re.search(r'(?<!\d)(\d{1,2})\s*号?(?:出入口|出口|口)', n)
    return m.group(1).upper() if m else None


def step_flag(wh, lift):
    """1: step-free (a lift or level access) by the entrance's own tags, 0: steps only, None: not known"""
    wh, lift = (wh or '').strip().lower(), (lift or '').strip().lower()
    # 'limited' (often a staff-run stair lift that won't take a suitcase) counts as not known
    if wh in ('yes', 'designated') or lift in ('yes', 'only'): return 1
    return 0 if wh == 'no' else None


def side(st, e):
    """which side of the station an entrance is on ('' when it is at the middle)"""
    if metres(st, e) < 25: return ''
    dn = (e[0] - st[0]); de = (e[1] - st[1]) * math.cos(math.radians(st[0]))
    a = (math.degrees(math.atan2(de, dn)) + 360) % 360
    return ['north', 'north-east', 'east', 'south-east', 'south', 'south-west', 'west', 'north-west'][int((a + 22.5) // 45) % 8]


# (suffix, shortest stem): a direction word only splits off a name of two characters or more (汉中路 is Hanzhong Lu)
SUFFIX = [(x, 2) for x in ('东大街', '西大街', '南大街', '北大街', '东路', '西路', '南路', '北路', '中路')] + \
         [(x, 1) for x in ('步行街', '大街', '大道', '胡同', '广场', '路', '街', '巷', '道', '桥', '里')]
def street_pinyin(zh):
    """南京东路 -> Nanjing Donglu, 东直门外大街 -> Dongzhimenwai Dajie (as street signs spell them)"""
    def py(s):     # 长安 -> chang'an: an apostrophe where a syllable starting with a, o or e would run into the one before
        p = lazy_pinyin(s)
        return (p[0] + ''.join(("'" if x[:1] in ('a', 'o', 'e') else '') + x for x in p[1:])).capitalize() if p else ''
    for suf, k in SUFFIX:
        if zh.endswith(suf) and len(zh) - len(suf) >= k:
            return py(zh[:-len(suf)]) + ' ' + py(suf)
    return py(zh)


def clean_street(zh):
    """a road name fit to describe an exit: side roads become their main road; passages, car parks and the like don't count"""
    zh = re.sub(r'(辅路|辅道)$', '', zh or '')
    if not zh or re.search(r'[0-9０-９]|通道|地下|过街|出入口|站|停车|小区|隧道|匝道|天桥|入口|出口', zh): return None
    return zh


def _key(letter):
    m = re.fullmatch(r'([A-Z]?)(\d*)([A-Z]?)', letter)
    return (m.group(1), int(m.group(2) or 0), m.group(3)) if m else (letter, 0, '')


def assign(entrances, stations):
    """{station id: [{'letter', 'lat', 'lon'}, …]}: each entrance goes to the station it is named for (within 600 m),
    else the nearest station within 350 m; one entrance per letter (the nearest to the station), letters in order.
    'step' speaks for every entrance with that letter: 1 when any is step-free, 0 when all have only steps, else None"""
    grid = {}; steps = {}
    for s in stations: grid.setdefault((int(s['ll'][0] * 100), int(s['ll'][1] * 100)), []).append(s)
    out = {}
    for e in entrances:
        letter = exit_letter(e.get('ref', ''), e.get('name', ''))
        if not letter: continue
        p = (e['lat'], e['lon']); gx, gy = int(p[0] * 100), int(p[1] * 100)
        cand = [(metres(p, s['ll']), s) for dx in (-1, 0, 1) for dy in (-1, 0, 1) for s in grid.get((gx + dx, gy + dy), [])]
        cand = [c for c in cand if c[0] <= NAMED]
        if not cand: continue
        named = [c for c in cand if e.get('name') and re.sub('站$', '', c[1]['zh']) in e['name']]
        # a street tram or light-rail stop has no entrances of its own: it only takes one named for it, and only
        # when no metro station is near (HK exits are named after streets that tram stops are named after too)
        cand = [c for c in cand if not c[1].get('tram')]
        if cand: named = [c for c in named if not c[1].get('tram')]
        if not named and not cand: continue
        d, s = min(named, key=lambda c: c[0]) if named else min(cand, key=lambda c: c[0])
        if not named and d > NEAR: continue
        out.setdefault(s['id'], {}); steps.setdefault((s['id'], letter), []).append(e.get('step'))
        old = out[s['id']].get(letter)
        if not old or d < old[0]: out[s['id']][letter] = (d, {'letter': letter, 'lat': p[0], 'lon': p[1], 'step': e.get('step')})
    for (sid, letter), fs in steps.items(): out[sid][letter][1]['step'] = 1 if 1 in fs else 0 if set(fs) == {0} else None
    return {k: [v[x][1] for x in sorted(v, key=_key)] for k, v in out.items()}


# ---------- downloads ----------
def fetch_entrances():
    q = '''PREFIX osmkey: <https://www.openstreetmap.org/wiki/Key:>
PREFIX geo: <http://www.opengis.net/ont/geosparql#>
SELECT ?e ?ref ?name ?wkt ?wh ?lift WHERE { ?e osmkey:railway "subway_entrance" . ?e geo:hasGeometry/geo:asWKT ?wkt .
  OPTIONAL { ?e osmkey:ref ?ref } OPTIONAL { ?e osmkey:name ?name } OPTIONAL { ?e osmkey:wheelchair ?wh } OPTIONAL { ?e osmkey:elevator ?lift } }'''
    u = 'https://qlever.cs.uni-freiburg.de/api/osm-planet?' + urllib.parse.urlencode({'query': q, 'action': 'tsv_export'})
    for i in range(4):
        try:
            d = urllib.request.urlopen(urllib.request.Request(u, headers={'Accept': 'text/tab-separated-values', 'User-Agent': UA}), timeout=600).read(); break
        except Exception as ex:
            if i == 3: raise
            print('  entrances: retrying after', ex, flush=True); time.sleep(30 * (i + 1))
    os.makedirs(CACHE, exist_ok=True); open(ENT, 'wb').write(d)
    print(f'entrances: {d.count(b"\n") - 1} worldwide', flush=True)


def read_entrances():
    out = []
    for line in open(ENT, encoding='utf-8').read().split('\n')[1:]:
        r = line.split('\t')
        if len(r) < 4: continue
        m = re.search(r'POINT\(([-\d.]+) ([-\d.]+)\)', r[3])
        if not m: continue
        lon, lat = float(m.group(1)), float(m.group(2))
        if 73 < lon < 135 and 18 < lat < 54:
            un = lambda s: s.strip().strip('"').replace('\\"', '"')
            out.append({'ref': un(r[1]), 'name': un(r[2]), 'lat': lat, 'lon': lon,
                        'step': step_flag(un(r[4]), un(r[5]) if len(r) > 5 else '') if len(r) > 4 else None})
    return out


def _wkb_lines(b):
    """points of a WKB LineString / MultiLineString as [(lon, lat), …] lists"""
    def one(o):
        bo = '<' if b[o] == 1 else '>'; t = struct.unpack_from(bo + 'I', b, o + 1)[0] % 1000
        if t == 2:
            n = struct.unpack_from(bo + 'I', b, o + 5)[0]
            return [list(struct.iter_unpack(bo + 'dd', b[o + 9:o + 9 + 16 * n]))], o + 9 + 16 * n
        if t == 5:
            n = struct.unpack_from(bo + 'I', b, o + 5)[0]; o += 9; ls = []
            for _ in range(n):
                l, o = one(o); ls += l
            return ls, o
        return [], len(b)
    return one(0)[0]


def _seg_m(p, a, b):
    """metres from point p (lat, lon) to segment a-b ((lon, lat) pairs)"""
    k = 111000; c = math.cos(math.radians(p[0]))
    ax, ay, bx, by = (a[0] - p[1]) * k * c, (a[1] - p[0]) * k, (b[0] - p[1]) * k * c, (b[1] - p[0]) * k
    dx, dy = bx - ax, by - ay; L = dx * dx + dy * dy
    t = 0 if L == 0 else max(0, min(1, -(ax * dx + ay * dy) / L))
    return math.hypot(ax + t * dx, ay + t * dy)


def fetch_streets(points, merge=False):
    """nearest named road within STREET_M of each entrance -> {"lat,lon": name, or '' when none};
    merge: add these points to the saved streets instead of replacing them"""
    import pyarrow.compute as pc, pyarrow.fs as pfs, pyarrow.parquet as pq
    s3 = pfs.S3FileSystem(anonymous=True, region='us-west-2')
    rel = sorted(f.path.rsplit('/', 1)[-1] for f in s3.get_file_info(pfs.FileSelector('overturemaps-us-west-2/release/')) if f.type == pfs.FileType.Directory)[-1]
    base = f'overturemaps-us-west-2/release/{rel}/theme=transportation/type=segment/'
    grid = {}
    for p in points: grid.setdefault((int(p[0] * 100), int(p[1] * 100)), []).append(p)
    X0, X1 = min(p[1] for p in points) - 0.01, max(p[1] for p in points) + 0.01
    Y0, Y1 = min(p[0] for p in points) - 0.01, max(p[0] for p in points) + 0.01
    best = {}; t = time.time(); n = 0
    for f in s3.get_file_info(pfs.FileSelector(base)):
        if not f.path.endswith('.parquet'): continue
        pf = pq.ParquetFile(f.path, filesystem=s3); md = pf.metadata
        ix = {md.schema.column(i).path: i for i in range(md.num_columns)}
        for r in range(md.num_row_groups):
            g = md.row_group(r); st = lambda c: g.column(ix[c]).statistics
            if st('bbox.xmin').min > X1 or st('bbox.xmax').max < X0 or st('bbox.ymin').min > Y1 or st('bbox.ymax').max < Y0: continue
            tb = pf.read_row_group(r, columns=['subtype', 'names', 'geometry', 'bbox'])
            tb = tb.filter(pc.and_(pc.equal(tb['subtype'], 'road'), pc.is_valid(pc.struct_field(tb['names'], 'primary'))))
            for row in tb.select(['names', 'geometry', 'bbox']).to_pylist():
                bb = row['bbox']; near = []
                for gx in range(int((bb['ymin'] - 0.001) * 100), int((bb['ymax'] + 0.001) * 100) + 1):
                    for gy in range(int((bb['xmin'] - 0.001) * 100), int((bb['xmax'] + 0.001) * 100) + 1):
                        near += grid.get((gx, gy), [])
                if not near: continue
                name = clean_street(row['names']['primary'])
                if not name or not re.search(r'[\u4e00-\u9fff]', name): continue
                for line in _wkb_lines(row['geometry']):
                    for p in near:
                        d = min(_seg_m(p, line[i], line[i + 1]) for i in range(len(line) - 1)) if len(line) > 1 else 1e9
                        if d <= STREET_M and d < best.get(p, (1e9,))[0]: best[p] = (d, name)
                n += 1
            del tb
    got = {f'{p[0]:.6f},{p[1]:.6f}': best[p][1] if p in best else '' for p in points}
    json.dump({**(json.load(open(STREETS)) if merge and os.path.exists(STREETS) else {}), **got}, open(STREETS, 'w'), ensure_ascii=False)
    print(f'streets: {len(best)} of {len(points)} entrances have a named road within {STREET_M} m ({n} roads, {time.time() - t:.0f} s)', flush=True)


def stations():
    """every metro, light-rail and tram station with a known position: downloadable cities, and the built-in ones too
    (build_region.py keeps the hand-made Wikipedia exit lists there and uses these only where a station has none)"""
    D = json.load(open(os.path.join(SRC, 'data_region.json')))
    tram = {l['id'] for l in D['lines'] if l.get('kind') == 'tram'}
    return [dict(s, tram=bool(s.get('lines')) and all(x in tram for x in s['lines']))
            for s in D['stations'] if s.get('kind') != 'rail' and s.get('ll') and not s.get('est')]


def has_flags():
    """does the saved download have the step-free tags? (downloads from before Dec 2026 don't)"""
    with open(ENT) as f: return '?wh' in f.readline()


def step_flags():
    """{station id: {letter: 1|0}} for every station, from the cached entrance download"""
    out = {}
    for sid, es in assign(read_entrances(), stations()).items():
        f = {e['letter']: e['step'] for e in es if e.get('step') is not None}
        if f: out[sid] = f
    return dict(sorted(out.items()))


def compute():
    """{station id: [[letter, side, street_zh, street_py, lat, lon], …]} from the cached downloads"""
    ST = stations(); byid = {s['id']: s for s in ST}
    a = assign(read_entrances(), ST)
    streets = json.load(open(STREETS))     # missing: not remade, or every exit would lose its street name
    out = {}
    for sid, es in sorted(a.items()):
        if len(es) < 2: continue
        rows = []
        for e in es:
            zh = clean_street(streets.get(f"{e['lat']:.6f},{e['lon']:.6f}", '')) or ''
            rows.append([e['letter'], side(byid[sid]['ll'], (e['lat'], e['lon'])), zh, street_pinyin(zh) if zh else '', round(e['lat'], 6), round(e['lon'], 6)])
        out[sid] = rows
    return out


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else ''
    if mode == '--new-streets':      # street names only for entrances not looked up yet (after a change to which entrances count)
        known = json.load(open(STREETS)) if os.path.exists(STREETS) else {}
        pts = sorted(p for p in {(e['lat'], e['lon']) for v in assign(read_entrances(), stations()).values() for e in v} if f'{p[0]:.6f},{p[1]:.6f}' not in known)
        print(f'{len(pts)} entrances to look up', flush=True)
        if pts: fetch_streets(pts, merge=True)
    elif mode == '--entrances':      # entrances again (e.g. for new step-free tags), street names from the cache
        fetch_entrances()
    elif mode != '--cached':
        fetch_entrances()
        ST = stations(); pts = sorted({(e['lat'], e['lon']) for v in assign(read_entrances(), ST).values() for e in v})
        fetch_streets(pts)
    if mode == '--fetch-only': return
    keep = not has_flags() and os.path.exists(STEP)
    sf = json.load(open(STEP)) if keep else step_flags()
    if keep: print('step-free flags: kept as they were (this download is from before the tags were asked for; run --entrances)')
    else: json.dump(sf, open(STEP, 'w'), ensure_ascii=False, separators=(',', ':'))
    print(f'step-free flags: {sum(len(v) for v in sf.values())} exits at {len(sf)} stations '
          f'({sum(x for v in sf.values() for x in v.values())} step-free) -> source/exits_step.json')
    out = compute()
    json.dump(out, open(OUT, 'w'), ensure_ascii=False, separators=(',', ':'))
    by = {}
    for s in stations(): by.setdefault(s['city'], [0, 0])[0] += 1
    for sid in out: by[sid.split(':')[0]][1] += 1
    print('  '.join(f'{c}:{v[1]}/{v[0]}' for c, v in sorted(by.items(), key=lambda x: -x[1][1] / x[1][0])))
    print(f'{len(out)} stations with exits ({sum(len(v) for v in out.values())} exits), '
          f'{sum(1 for v in out.values() for e in v if e[2])} with a street name -> source/exits_osm.json')


if __name__ == '__main__':
    main()
