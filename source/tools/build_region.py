"""Build data_region.json: the Guangzhou + Shenzhen data (data.json) plus Foshan, Dongguan,
Hong Kong, Macau, trams, and intercity / high-speed rail, joined into one network.

  python3 source/tools/build_region.py

Station ids: CITY:中文 (metro / tram / light rail) and R:中文 (railway stations).
Links join stations of different systems: metro <-> railway station, border crossings, short walks.
"""
import json, math, os, re, sys, html
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import region_lines as RL
import pack_meta as PM
import ast as _ast
for _n in _ast.walk(_ast.parse(open(PM.__file__).read())):   # a repeated key in a dict silently drops the first value
    if isinstance(_n, _ast.Dict):
        _ks = [k.value for k in _n.keys if isinstance(k, _ast.Constant)]
        if len(_ks) != len(set(_ks)): sys.exit(f'pack_meta.py line {_n.lineno}: key used twice: {sorted({k for k in _ks if _ks.count(k) > 1})}')
import coords_region as CR
from pypinyin import lazy_pinyin

B = RL.B
base = json.load(open(B + 'data.json'))
ST = {}
# where the stations really are (tools/station_pos.py): positions read off Chinese maps are 0.6 to 1.2 km out, a phone's are not
TRUE = json.load(open(B + 'coords_true.json'))
def true_ll(sid, line, ll):
    t = TRUE.get(sid, {}); p = [] if isinstance(line, str) else [t[l] for l in line if l in t] or list(t.values())     # a list of lines: the middle of the interchange
    q = t.get(line) if isinstance(line, str) else [round(sum(x[k] for x in p) / len(p), 6) for k in (0, 1)] if p and max(hav(p[0], x) for x in p) < 1 else p[0] if p else None
    return q if q and (not ll or hav(q, ll) > .2) else ll
def hav(a, b):
    if not a or not b: return 9999
    R = 6371; t = math.pi / 180
    dl = (b[0] - a[0]) * t; dn = (b[1] - a[1]) * t
    h = math.sin(dl / 2) ** 2 + math.cos(a[0] * t) * math.cos(b[0] * t) * math.sin(dn / 2) ** 2
    return 2 * R * math.asin(math.sqrt(h))
for s in base['stations']:
    s = dict(s); s['city'] = s['id'].split(':')[0]; s['ll'] = true_ll(s['id'], s['lines'], s.get('ll')); ST[s['id']] = s
LINES = []
for l in base['lines']:
    l = dict(l); l['kind'] = 'metro'; LINES.append(l)

OPTS = dict(CR.candidates())
FS2 = json.load(open(B + 'coords_links.json')).get('Line 2 (Foshan Metro)', {}) if os.path.exists(B + 'coords_links.json') else {}
OSM = json.load(open(B + 'coords_osm.json')) if os.path.exists(B + 'coords_osm.json') else {}   # tools/coords_osm.py
def coord(key, en=None):
    if key.startswith('WH:') and key in OSM: return OSM[key]
    c = CR.lookup(OPTS.get(key, []))
    if not c and en and key.startswith('FS:'):
        c = FS2.get(f'{en} station')
    if not c: c = OSM.get(key)
    return [round(c[0], 6), round(c[1], 6)] if c else None

CENTRE = {'GZ': (23.13, 113.26), 'FS': (23.02, 113.12), 'SZ': (22.60, 114.05), 'DG': (22.95, 113.80), 'HK': (22.36, 114.13),
          'MO': (22.16, 113.56), 'WH': (30.59, 114.30)}

# ---------- metro, tram and light-rail lines ----------
MAPLL = json.load(open(B + 'coords_dg_map.json'))

def fill_missing(ids):
    """interpolate / extrapolate coordinates along a line for stations without any"""
    pts = [ST[i]['ll'] for i in ids]
    known = [k for k, p in enumerate(pts) if p]
    if not known: return
    for k, p in enumerate(pts):
        if p: continue
        lo = max([j for j in known if j < k], default=None); hi = min([j for j in known if j > k], default=None)
        if lo is not None and hi is not None:
            f = (k - lo) / (hi - lo); a, b = pts[lo], pts[hi]
            q = [a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f]
        else:
            ref = lo if lo is not None else hi
            nb = [j for j in known if j != ref]
            if nb:
                o = nb[-1] if lo is not None else nb[0]
                d = [pts[ref][0] - pts[o][0], pts[ref][1] - pts[o][1]]; n = abs(k - ref) / max(abs(ref - o), 1)
                q = [pts[ref][0] + d[0] * n, pts[ref][1] + d[1] * n]
            else:
                q = [pts[ref][0] + 0.004 * (k - ref), pts[ref][1]]
        ST[ids[k]]['ll'] = [round(q[0], 6), round(q[1], 6)]; ST[ids[k]]['est'] = True
    for k in range(len(pts)): pts[k] = ST[ids[k]]['ll']

for l in RL.METRO:
    city = l['city']; ids = []
    for s in l['st']:
        zh = s['zh']; c = true_ll(city + ':' + zh, l['id'], s.get('ll') or coord(city + ':' + zh, s['en']))
        if not c: c = MAPLL.get(city + ':' + zh)   # read off a georeferenced line map (Dongguan Line 1)
        if c and city in CENTRE and hav(c, CENTRE[city]) > 70: c = None          # wrong article
        match = None
        for pref in [city] + (['GZ'] if city == 'FS' else []) + (['FS'] if city == 'GZ' else []):
            sid = f'{pref}:{zh}'
            if sid in ST and (not c or not ST[sid].get('ll') or hav(c, ST[sid]['ll']) < 1.5):
                match = sid; break
        if match:
            if l['id'] not in ST[match]['lines']: ST[match]['lines'].append(l['id'])
            if c and ST[match].get('est'): ST[match]['ll'] = c; ST[match].pop('est', None)   # a later line knows where it really is
            ids.append(match)
        else:
            sid = f'{city}:{zh}'
            if sid in ST: sys.exit(f"{l['id']} {zh}: {hav(c, ST[sid]['ll']):.1f} km from the station of that name on {ST[sid]['lines']}. Give one of them another name (fix, 'rename' in pack_meta.py)")
            ST[sid] = dict(id=sid, en=s['en'], zh=zh, ll=c, lines=[l['id']], city=city, **({'est': True} if not c else {}))
            ids.append(sid)
    assert len(set(ids)) == len(ids), (l['id'], ids)
    fill_missing(ids)
    lp = {}
    if l.get('loop'):
        pts = [ST[i]['ll'] for i in ids]
        area = sum(pts[k][1] * pts[(k + 1) % len(pts)][0] - pts[(k + 1) % len(pts)][1] * pts[k][0] for k in range(len(pts)))
        lp = {'loop': True, 'fwdCCW': area > 0}
    LINES.append(dict(id=l['id'], city=city, name=l['name'], color=l['color'], st=ids, kind=l.get('kind', 'metro'),
                      **({'note': l['note']} if l.get('note') else {}), **{k: l[k] for k in ('open', 'shut') if l.get(k)}, **lp))

# Guangfo line: stations west of the city boundary are in Foshan (for display only)
GF_FS = ['新城东', '东平', '世纪莲', '澜石', '魁奇路', '季华园', '同济路', '祖庙', '普君北路', '朝安', '桂城', '南桂路', '𧒽岗', '雷岗', '千灯湖', '金融高新区', '龙溪', '菊树']
for z in GF_FS:
    for pref in ('GZ', 'FS'):
        if f'{pref}:{z}' in ST: ST[f'{pref}:{z}']['city'] = 'FS'
for sid in ('GZ:龙溪',):
    if sid in ST: ST[sid]['city'] = 'GZ'

# ---------- rail ----------
RAILCOL = {'G': '#b5121b', 'G/D': '#b5121b', 'D': '#8a5a2b', 'C': '#0b6fb8', 'C/D': '#4b5563'}
RCLL = json.load(open(B + 'coords_rail_cn.json')) if os.path.exists(B + 'coords_rail_cn.json') else {}   # tools/rail_cn_ll.py
for z, r in RL.R.items():
    sid = 'R:' + z
    c = RCLL.get(z) if z in RL.RC_NEW else coord(sid)
    ST[sid] = dict(id=sid, en=r['en'], zh=z, ll=c, lines=[], city=r['city'], kind='rail', **({'est': True} if not c else {}),
                   **({'big': True} if r['big'] else {}))
# rail stations whose article had no coordinates: same-name metro station, else approximate values
RAIL_LL = {'五华': [24.0595, 115.6276], '兴宁南': [24.1051, 115.7876], '湛江西': [21.205, 110.318], '湛江北': [21.335, 110.355], '茂名': [21.664, 110.918], '茂名南': [21.555, 110.95],
           '马踏': [21.62, 111.25], '阳西': [21.75, 111.62], '阳江北': [21.98, 111.97], '阳春东': [22.2, 111.83],
           '新兴南': [22.66, 112.23], '佛肇': [22.93, 112.88], '阳江': [21.88, 111.92], '电白': [21.53, 111.02],
           '吴川': [21.45, 110.78], '开平南': [22.32, 112.69], '恩平': [22.18, 112.3], '江门': [22.555, 113.05],
           '珠海机场': [22.005, 113.375], '三灶东': [22.04, 113.4], '横琴': [22.137, 113.543], '十字门': [22.142, 113.542],
           '湾仔北': [22.2, 113.53], '乐昌东': [25.13, 113.37], '河源北': [23.8, 114.68], '河源东': [23.73, 114.74]}
for z, r in RL.R.items():
    s = ST['R:' + z]
    if s.get('ll'): continue
    if z in RAIL_LL: s['ll'] = RAIL_LL[z]; s['est'] = True; continue
    for m in ST.values():
        if m.get('kind') != 'rail' and m.get('ll') and m['zh'] in (z, z + '站', z + '火车站'):
            s['ll'] = m['ll']; s.pop('est', None); break
for z in RL.R:
    s = ST['R:' + z]; t = true_ll(s['id'], 'rail', s.get('ll'))
    if t != s.get('ll'): s['ll'] = t; s.pop('est', None)
for s in ST.values():   # OpenStreetMap position for anything still estimated (incl. base Guangzhou / Shenzhen data)
    if s.get('est') and s['id'] in OSM: s['ll'] = OSM[s['id']]; s.pop('est', None)
for s in RL.RAIL:
    ids = ['R:' + z for z in s['st']]
    for i in ids: ST[i]['lines'].append(s['id'])
    fill_missing(ids)
    LINES.append(dict(id=s['id'], city='R', name=s['name'], color=RAILCOL.get(s['trains'], '#555'), st=ids, kind='rail',
                      trains=s['trains'], every=s['every'], speed=s['speed'], rate=s['rate'],
                      **RL.RC.table(s, {z: ST['R:' + z]['ll'] for z in s['st']}), **({'note': s['note']} if s.get('note') else {})))
# ---------- ferries, bridge buses, Macau peninsula bus/taxi ----------
MODECOL = {'ferry': '#1d6fb8', 'bus': '#c99a00'}
for sid, (en, zh, city, ll, bd, al) in RL.TERM.items():
    ST[sid] = dict(id=sid, en=en, zh=zh, ll=ll, lines=[], city=city, kind='rail', board=bd, alight=al)
for id_, name, mode, every, mins, fare, ids, note in RL.BOATBUS:
    for i in ids: ST[i]['lines'].append(id_); ST[i].setdefault('term', mode)
    LINES.append(dict(id=id_, city='R', name=name, color=MODECOL[mode], st=ids, kind='rail', mode=mode,
                      trains='Ferry' if mode == 'ferry' else 'Bus', every=every, mins=mins, speed=40, rate=0, fare=fare, note=note))
mc = []
for sid, en, zh, ll in RL.MOCITY:
    if sid not in ST: ST[sid] = dict(id=sid, en=en, zh=zh, ll=ll, lines=[], city='MO')
    ST[sid]['lines'].append('MOCITY'); mc.append(sid)
LINES.append(dict(id='MOCITY', city='MO', name='Macau bus or taxi', color='#8a8f9c', st=mc, kind='bus',
                  note='The light rail does not reach the Macau peninsula yet. Buses cost MOP 6 (Macau Pass or exact cash); a taxi across the peninsula is about MOP 40–80.'))

# board / alight times (security, ticket and ID checks; immigration at West Kowloon)
for sid, s in ST.items():
    if s.get('kind') == 'rail' and 'board' not in s:
        s['board'], s['alight'] = (40, 25) if sid == 'R:香港西九龍' else (22, 10) if s.get('big') else (15, 7)

# ---------- links ----------
LINKS = []; have = set()
def link(a, b, mins, kind, note=''):
    k = tuple(sorted((a, b)))
    if k in have or a not in ST or b not in ST: return
    have.add(k); LINKS.append([a, b, round(mins, 1), kind] + ([note] if note else []))
for a, b, m, kind, note in RL.LINKS: link(a, b, m, kind, note)
MANUAL = [('R:深圳', 'SZ:罗湖', 4), ('R:深圳机场', 'SZ:机场', 8), ('R:南沙北', 'GZ:庆盛', 5), ('R:新塘南', 'GZ:新塘', 8),
          ('R:广州', 'GZ:广州火车站', 4), ('R:福田', 'SZ:福田', 3), ('R:广州长隆', 'GZ:汉溪长隆', 8), ('R:西平西', 'DG:西平', 8), ('R:珠海', 'R:珠海', 0),
          ('R:北京北', 'BJ:西直门', 8)]
for a, b, m in MANUAL:
    if a != b: link(a, b, m, 'rail')
metro = [s for s in ST.values() if s.get('kind') != 'rail']
def near(a, b): return a.get('ll') and b.get('ll') and abs(a['ll'][0] - b['ll'][0]) < .006 and abs(a['ll'][1] - b['ll'][1]) < .012      # 660 m or more apart otherwise: not worth measuring
for r in [s for s in ST.values() if s.get('kind') == 'rail' and not s.get('term')]:
    z = r['zh']
    for s in metro:
        names = {z, z + '站', z + '火车站', z + '站站'}
        if s['zh'] in names and hav(r['ll'], s['ll']) < 3:
            link(r['id'], s['id'], 4, 'rail')
    for s in metro:
        if not near(r, s): continue
        d = hav(r['ll'], s['ll'])
        if d < 0.5 and not (r.get('est') or s.get('est')):
            link(r['id'], s['id'], 3 + d * 1000 / 70, 'rail')
# short walks between metro / tram stations of different ids (e.g. tram stop next to a metro station)
for i, a in enumerate(metro):
    for b in metro[i + 1:]:
        if not near(a, b) or a['id'] == b['id'] or set(a['lines']) & set(b['lines']) or a.get('est') or b.get('est'): continue
        d = hav(a['ll'], b['ll'])
        if d < 0.3: link(a['id'], b['id'], 3 + d * 1000 / 70, 'walk')

# ---------- search helpers ----------
for s in ST.values():      # some OpenStreetMap names are all capitals: "ZHENGZHOU YIZHONG" (short ones are initials)
    if re.fullmatch(r"[A-Z' ]{5,}", s['en']): s['en'] = ' '.join(w.capitalize() for w in s['en'].split(' '))
linked = {x for l in LINKS if l[3] == 'rail' for x in l[:2]}
for s in ST.values():
    if 'py' not in s:
        s['py'] = ''.join(lazy_pinyin(re.sub(r'站$', '', s['zh']))).lower()
    if s.get('kind') == 'rail' and s['id'] in linked:
        s['hide'] = True            # the metro station next to it stands for it in search
    s.setdefault('al', [])
    if s.get('kind') == 'rail': s['al'] = s['al'] + [s['en'] + ' railway', s['en'] + ' station']
for sid, al in {'HK:機場': ['hong kong airport', 'hkia', 'chek lap kok'], 'MO:機場': ['macau airport'], 'R:珠海机场': ['zhuhai airport'],
                'HK:中環': ['central hk'], 'T:港澳碼頭': ['macau ferry', 'turbojet', 'shun tak', 'hong kong macau ferry'], 'T:外港碼頭': ['outer harbour', 'macau ferry terminal'],
                'T:氹仔客運碼頭': ['taipa ferry', 'cotai water jet'], 'T:蛇口邮轮中心': ['shekou ferry', 'shekou port', 'shekou cruise'],
                'T:香港口岸': ['hzmb', 'bridge bus', 'hong kong port', 'hzmb hong kong'], 'T:珠海口岸': ['hzmb zhuhai', 'zhuhai port'],
                'T:澳門口岸': ['hzmb macau', 'macau port'], 'MO:關閘': ['barrier gate', 'portas do cerco', 'gongbei', 'border gate'],
                'MO:新馬路': ['senado square', 'largo do senado', 'macau city centre', 'ruins of st pauls'], 'R:香港西九龍': ['west kowloon', 'hong kong high speed rail', 'xrl'],
                'HK:羅湖': ['lo wu border', 'luohu border'], 'HK:落馬洲': ['lok ma chau border', 'futian border'],
                'R:珠海': ['gongbei', 'gongbei border', 'zhuhai station'], 'MO:橫琴': ['hengqin port', 'hengqin border'],
                'HK:迪士尼': ['disneyland'], 'HK:海洋公園': ['ocean park'],
                'BJ:运河商务区': ['tongzhou beiguan', '通州北关'], 'JN:遥墙机场南': ['jichangnan', '机场南']}.items():   # the last two: their old names
    if sid in ST: ST[sid]['al'] = ST[sid]['al'] + al

CITIES = {'GZ': ['Guangzhou', '广州'], 'FS': ['Foshan', '佛山'], 'SZ': ['Shenzhen', '深圳'], 'DG': ['Dongguan', '东莞'],
          'HK': ['Hong Kong', '香港'], 'MO': ['Macau', '澳门'], 'ZH': ['Zhuhai', '珠海'], 'ZS': ['Zhongshan', '中山'],
          'JM': ['Jiangmen', '江门'], 'ZQ': ['Zhaoqing', '肇庆'], 'QY': ['Qingyuan', '清远'], 'SG': ['Shaoguan', '韶关'],
          'HZ': ['Huizhou', '惠州'], 'SW': ['Shanwei', '汕尾'], 'ST': ['Shantou', '汕头'], 'CZ': ['Chaozhou', '潮州'],
          'JY': ['Jieyang', '揭阳'], 'MZ': ['Meizhou', '梅州'], 'HY': ['Heyuan', '河源'], 'YJ': ['Yangjiang', '阳江'],
          'MM': ['Maoming', '茂名'], 'ZJ': ['Zhanjiang', '湛江'], 'YF': ['Yunfu', '云浮'],
          **{k: [v['en'], v['zh']] for k, v in PM.CITIES.items()}, 'CS': ['Changsha', '长沙'], 'CZW': ['Chenzhou', '郴州'], 'HYS': ['Hengyang', '衡阳'], 'YYE': ['Yueyang', '岳阳'],
          **{k: list(v) for k, v in RL.RC.TOWNS.items()}}

# ---------- checks ----------
_on = {i for l in LINES for i in l['st']} | {x for l in LINKS for x in l[:2]}
assert all(i in _on for i, x in ST.items() if x.get('kind') == 'rail'), ('a railway station without a train: it could be chosen, and no trip would reach it', [i for i, x in ST.items() if x.get('kind') == 'rail' and i not in _on])
_ids = [l['id'] for l in LINES]
assert len(set(_ids)) == len(_ids), ('two lines with one id: the app would only know the last or the first', sorted({i for i in _ids if _ids.count(i) > 1}))
warn = []
for l in LINES:
    if l['kind'] != 'rail': continue
    p = [ST[i]['ll'] for i in l['st']]
    for k in range(1, len(p) - 1):
        if hav(p[k - 1], p[k + 1]) + 3 < max(hav(p[k - 1], p[k]), hav(p[k], p[k + 1])):
            warn.append(f"{l['id']}: {l['st'][k]} looks out of order")
est = [s['id'] for s in ST.values() if s.get('est')]
import places as PL
PLACES = [list(p) for p in PL.PLACES if p[2] in ST]
assert len(PLACES) == len(PL.PLACES), [p for p in PL.PLACES if p[2] not in ST]
EX = json.load(open(B + 'exits_cache.json')) if os.path.exists(B + 'exits_cache.json') else {}
def _cx(t):
    t = html.unescape(t).replace('\u00a0', ' '); t = re.sub(r'(\d+x)?\d+px\b\s*(-{2,})?|\bthumb\|.*$|\|thumb\b.*$', '', t); t = re.sub(r'\(\s*\)', '', t); t = re.sub(r'(\s*,\s*)+', ', ', t); t = re.sub(r'\s+', ' ', t)
    return t.strip(' ,;')
# the English list is wrong or old there: the sign (Chinese Wikipedia) and the street on the map (OpenStreetMap) agree on another one
EXFIX = {('GZ:文化公园', 'D'): "Zhen'an Road", ('GZ:文化公园', 'E'): "Liu'ersan Road", ('SZ:机场东', 'D'): "Bao'an Boulevard (W)", ('GZ:杨箕', 'F'): 'Gonghe Lu', ('HK:落馬洲', 'A'): 'Ha Wan Tsuen',
         ('GZ:琶洲', 'E'): 'Yuejiang Middle Road, Huizhan East Road: Canton Fair Complex Area B, Canton Fair Complex East station'}
for (k, c), t in EXFIX.items(): EX[k] = [[a, t if a == c else b] for a, b in EX[k]]
EXITS = {k: [[c, _cx(t)] for c, t in v if len(_cx(t)) >= 3 and not re.match(r'^(\d+px)+$|^reserved$', _cx(t), re.I)] for k, v in EX.items() if v and k in ST}
EXITS = {k: v for k, v in EXITS.items() if v}
# downloadable cities: exits from OpenStreetMap entrances (tools/osm_exits.py), "south-east · 南大街 Nan Dajie";
# hand-made exit lists above win
OX = json.load(open(B + 'exits_osm.json')) if os.path.exists(B + 'exits_osm.json') else {}
for k, v in OX.items():
    if k in ST and k not in EXITS:
        EXITS[k] = [[e[0], ' · '.join(x for x in (e[1], (e[2] + ' ' + e[3]).strip()) if x)] for e in v]
# step-free flags from OpenStreetMap entrance tags (tools/osm_exits.py), matched by exact exit letter: [code, text, 1|0]
SF = json.load(open(B + 'exits_step.json')) if os.path.exists(B + 'exits_step.json') else {}
for k, v in EXITS.items():
    for e in v:
        if e[0] in SF.get(k, {}): e.append(SF[k][e[0]])
# downloadable cities: places from Wikidata (tools/wd_places.py), with the walk in metres as a 7th field
PA = json.load(open(B + 'places_auto.json')) if os.path.exists(B + 'places_auto.json') else {'places': [], 'enrich': {}}
for p in PLACES:     # hand-written places in those cities: the walk, the exit and Wikidata's English name as a search word
    e = PA['enrich'].get(f'{p[0]}|{p[2]}')
    if e:
        p += [None] * (7 - len(p))
        # the other English name as one word: search drops spaces and matches word by word, so this matches "Giant Wild Goose"
        p[3] = (p[3] + ' ' + re.sub(r'\s+', '', e[2])).strip() if e[2] else p[3]; p[4] = p[4] or e[0]; p[6] = e[1]
PA = PA['places']
PLACES += [list(p) for p in PA if p[2] in ST]
if len(PA) != sum(1 for p in PA if p[2] in ST): print(f'places_auto: {len(PA) - sum(1 for p in PA if p[2] in ST)} place(s) left out (station gone)')
out = dict(stations=list(ST.values()), lines=LINES, links=LINKS, cities=CITIES, places=PLACES, exits=EXITS)
json.dump(out, open(B + 'data_region.json', 'w'), ensure_ascii=False, separators=(',', ':'))
print(f"{len(ST)} stations, {len(LINES)} lines, {len(LINKS)} links, {len(est)} estimated positions")
print('estimated:', ' '.join(est))
print('\n'.join(warn) or 'order ok')
