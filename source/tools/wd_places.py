"""Places people look for in the downloadable cities (sights, museums, parks, temples, universities, hospitals,
stadiums, shopping malls, squares…), from Wikidata, each tied to its nearest metro station and best exit.

  python3 source/tools/wd_places.py              ask Wikidata (one query per city), then write
  python3 source/tools/wd_places.py --cached     write from source/.cache/wd_places_CODE.json
  python3 source/tools/wd_places.py --fetch-only ask only (the monthly update check uses this)

-> source/places_auto.json  {"places": [[en, zh, station id, search words, exit or null, null, metres], …],
                             "enrich": {"en|station id": [exit, metres, extra search words], …}}
   places: the shape of tools/places.py entries, plus the walking distance in metres. Hand-written places in
   places.py win: a place with the same English (any case) or Chinese name is left out of "places", and instead
   gets the walk, the exit and Wikidata's English name from it ("enrich").
Rules: at least one Wikipedia article (sitelink); a station of the place's own city within 1,500 m, else the place is left out (the nearest, or the
one named after the place); per city
clamp(round(stations / 5), 20, 80) places, most Wikipedia articles (sitelinks) first.
Wikidata content is CC0. Needs tools/osm_exits.py's source/exits_osm.json for the best exit.
"""
import json, math, os, re, sys, time, urllib.parse, urllib.request

T = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, T)
SRC = os.path.join(T, '..'); CACHE = os.path.join(SRC, '.cache')
OUT = os.path.join(SRC, 'places_auto.json')
UA = 'LinExpressDataBot/1.0 (offline metro guide; one query per city)'
MAX_M = 1500
# kinds of place: Wikidata class -> the word added to search
ROOTS = [('Q33506', 'museum'), ('Q3918', 'university'), ('Q16917', 'hospital'), ('Q483110', 'stadium'),
         ('Q31374404', 'shopping mall'), ('Q43501', 'zoo'), ('Q167346', 'botanical garden'), ('Q194195', 'amusement park'),
         ('Q24354', 'theatre'), ('Q24398318', 'temple'), ('Q16560', 'palace'), ('Q82117', 'city gate'),
         ('Q839954', 'historic site'), ('Q174782', 'square'), ('Q12518', 'tower'), ('Q22698', 'park'), ('Q570116', 'sight')]
KIND = dict(ROOTS)
GENERIC = {'square', 'park', 'museum', 'temple', 'tower', 'stadium', 'zoo', 'hospital', 'university', 'church', 'palace', 'garden'}
SKIP = {'Q197889'}     # not places a visitor can go to: Zhongnanhai (government compound)


def metres(a, b):
    k = 111000
    return math.hypot((a[0] - b[0]) * k, (a[1] - b[1]) * k * math.cos(math.radians(a[0])))


try:
    from opencc import OpenCC
    _T2S = OpenCC('t2s').convert
except ImportError:      # without it traditional labels stay as they are
    _T2S = lambda z: z


def simplified(zh):
    """Wikidata's plain 'zh' label is often traditional: 金沙遺址博物館 -> 金沙遗址博物馆 (乾 kept: 乾清宫, not 干清宫)"""
    t = _T2S(zh)
    return ''.join(o if o == '乾' else n for o, n in zip(zh, t)) if len(t) == len(zh) else t


def _norm_zh(zh, czh):
    z = re.sub(r'[（(【\[].*?[）)】\]]', '', simplified(zh or ''))
    if czh: z = re.sub(f'^{re.escape(czh)}市?', '', z)
    return re.sub(r'[\W_·]', '', z)


def _norm_en(en, cen):
    e = re.sub(r'\(.*?\)', '', (en or '').lower()).replace('’', "'").replace("'", '')
    if cen:
        c = re.escape(cen.lower().replace("'", ''))
        e = re.sub(rf'\b(of|in)\s+{c}\b|,\s*{c}\b|^{c}\s+', ' ', e)
    return re.sub(r'[^a-z0-9]', '', re.sub(r'^\s*the\s+', '', e))


def same_place(a, b, city=None):
    """a and b are (en, zh); the same place with the city's name, brackets, punctuation or traditional characters added"""
    cen, czh = city or ('', '')
    na, nb = _norm_en(a[0], cen), _norm_en(b[0], cen)
    za, zb = _norm_zh(a[1], czh), _norm_zh(b[1], czh)
    return bool(na and na == nb) or bool(za and za == zb)


def display_name(en, zh, city=None):
    """names as shown: a bracketed note naming the city, China or a number is dropped ('Zhongshan Park (Beijing,
    China)', '欢乐谷（成都）', '南京号导弹驱逐舰 (131)'); other notes stay ('… (Ba Xian An)'); PLA unit abbreviations
    are spelled the way a visitor would say them ('PLAJLSF 904th Hospital' -> 'PLA 904th Hospital')"""
    cen, czh = city or ('', '')
    ok_en = {w.lower() for w in ('China', cen, cen.replace("'", '')) if w}; ok_zh = {w for w in (czh, czh + '市', '中国') if czh}
    def drop(note, zh_side):      # only the city and/or the country, or a bare number
        if re.fullmatch(r'\s*\d+\s*', note): return True
        parts = [x.strip() for x in re.split(r'[,，、]', note) if x.strip()]
        return bool(parts) and all((x in ok_zh) if zh_side else (x.lower() in ok_en) for x in parts)
    en = re.sub(r'\s*\(([^)]*)\)\s*$', lambda m: '' if drop(m.group(1), False) else m.group(0), en or '').strip()
    zh = re.sub(r'\s*[（(]([^）)]*)[）)]\s*$', lambda m: '' if drop(m.group(1), True) else m.group(0), zh or '').strip()
    en = re.sub(r'\bPLAJLSF\b', 'PLA', en); en = re.sub(r'\bPLAGF\b', 'PLA Army', en)
    return en, zh


def kind_word(it, en):
    """the search word for the kind of place; Wikidata files churches and mosques under 'temple'"""
    k = it.get('kind') or 'sight'
    if k == 'temple' and re.search(r'(?i)\b(church|cathedral|chapel)\b', en): return 'church'
    if k == 'temple' and re.search(r'(?i)\bmosque\b', en): return 'mosque'
    return k


def not_a_place(it, links):
    """a wiki category; a hospital or university that closed or is a former one; an old
    city (a settlement that is gone or only a historic site); a ride inside a park; a part of a better-known place in the list (a hall of the
    Forbidden City). links = {qid: Wikipedia articles} of the city's items. Wikidata's 'gone' and 'settlement' alone
    are not trusted: Old Summer Palace is 'dissolved', Olympic Green a 'settlement'"""
    en, zh = it.get('en') or '', it.get('zh') or ''
    if it.get('qid') in SKIP or en.startswith('Category:') or (it.get('ride') and it.get('parents')): return True
    if it.get('settle') and (it.get('gone') or it.get('kind') == 'historic site'): return True
    if any(q not in SKIP and links.get(q, -1) > it['links'] for q in it.get('parents') or []): return True
    if it.get('kind') in ('hospital', 'university'):
        return bool(it.get('gone') or re.match(r'(?i)(the )?former ', en) or '旧址' in simplified(zh))
    return False


def pick_places(items, stations, exits, curated, n, city=None):
    """[[en, zh, station id, words, exit, None, metres], …] for one city (stations = that city's stations, city = (en, zh));
    hand-written places of the same city win"""
    code = stations[0]['id'].split(':')[0] + ':' if stations else ''
    cur = [(c[0], c[1]) for c in curated if str(c[2]).startswith(code)]
    qids = {i['qid']: i['links'] for i in items}
    parks = [(i['lat'], i['lon']) for i in items if i.get('kind') == 'amusement park']
    seen, out = [], []
    for it in sorted(items, key=lambda x: -x['links']):
        en, zh = (it.get('en') or '').strip(), simplified((it.get('zh') or '').strip())
        if not en or not zh or en == zh or re.fullmatch(r'Q\d+', en) or not re.search('[A-Za-z]', en): continue
        if not_a_place(it, qids): continue
        if it.get('ride') and any(metres((it['lat'], it['lon']), q) < 1000 for q in parks): continue   # a ride inside a park
        en, zh = display_name(en, zh, city)
        if any(same_place((en, zh), c, city) for c in cur + seen): continue
        if re.search(r'(?i)\bstation\b', en) or zh.endswith('站'): continue      # stations are in the app already
        p = (it['lat'], it['lon'])
        d, s = min(((metres(p, s['ll']), s) for s in stations), key=lambda x: x[0], default=(1e9, None))
        if d > MAX_M: continue
        own = next((x for x in stations if x.get('zh') == zh), None)    # a station named after the place is its station, also when another is nearer
        if own:
            d, s = metres(p, own['ll']), own
            if d > MAX_M + 1000: continue      # another campus or branch; the station of that name is found anyway
        ex = exits.get(s['id']) if d <= MAX_M else None
        letter = min(ex, key=lambda e: metres(p, (e[4], e[5])))[0] if ex else None
        seen.append((en, zh))
        out.append([en, zh, s['id'], kind_word(it, en), letter, None, rnd(d) if d <= MAX_M else None])
        if len(out) >= n: break
    return out


def rnd(d):
    return int(round(d / 50) * 50) if d < 1000 else int(round(d / 100) * 100)


def enrich(items, stations, exits, curated, city=None):
    """hand-written places (places.py) at these stations get Wikidata's English name as a search word from the matching
    Wikidata place, and, when that place is well known (3+ articles) and within 800 m, the walk and the exit (unless they
    name one): {"en|station": [exit, metres or None, extra words]}"""
    out = {}
    for c in curated:
        en, zh, sid = c[0], c[1], c[2]
        if sid not in stations: continue
        hits = [i for i in items if same_place((i.get('en'), i.get('zh')), (en, zh), city)]
        if not hits: continue
        it = max(hits, key=lambda i: i['links']); p = (it['lat'], it['lon'])
        d = metres(p, stations[sid]['ll'])
        if d > MAX_M: continue
        strong = it['links'] >= 3 and d <= 800     # a human chose the station: a far or little-known match is likely bad data
        ex = exits.get(sid)
        own = c[4] if len(c) > 4 and c[4] else None
        letter = own or (min(ex, key=lambda e: metres(p, (e[4], e[5])))[0] if ex and strong else None)
        alias = it['en'].lower() if it.get('en') and _norm_en(it['en'], '') != _norm_en(en, '') else ''
        if alias and (alias in GENERIC or len(_norm_en(alias, '')) < 4): alias = ''     # 'square' would match every square
        if not strong and not alias: continue
        out[f'{en}|{sid}'] = [letter, rnd(d) if strong else None, alias]
    return out


def query(box):
    roots = ' '.join('wd:' + q for q, _ in ROOTS)
    return f'''SELECT ?i ?en ?zhh ?zhc ?zh ?links ?ll (GROUP_CONCAT(DISTINCT STRAFTER(STR(?root), "entity/")) AS ?roots) WHERE {{
  SERVICE wikibase:box {{ ?i wdt:P625 ?ll . bd:serviceParam wikibase:cornerWest "Point({box[0]} {box[1]})"^^geo:wktLiteral .
                          bd:serviceParam wikibase:cornerEast "Point({box[2]} {box[3]})"^^geo:wktLiteral . }}
  ?i wikibase:sitelinks ?links . FILTER(?links >= 1)
  VALUES ?root {{ {roots} }} ?i wdt:P31/wdt:P279* ?root .
  ?i rdfs:label ?en FILTER(LANG(?en) = "en")
  OPTIONAL {{ ?i rdfs:label ?zhh FILTER(LANG(?zhh) = "zh-hans") }} OPTIONAL {{ ?i rdfs:label ?zhc FILTER(LANG(?zhc) = "zh-cn") }}
  OPTIONAL {{ ?i rdfs:label ?zh FILTER(LANG(?zh) = "zh") }}
}} GROUP BY ?i ?en ?zhh ?zhc ?zh ?links ?ll'''


def ask(code, box, depth=0):
    """query rows for a box; a box too big for the 60 s limit (an error 500 or timeout) is split into quarters"""
    u = 'https://query.wikidata.org/sparql?' + urllib.parse.urlencode({'query': query(box), 'format': 'json'})
    for i in range(4):
        try:
            return json.load(urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': UA}), timeout=120))['results']['bindings']
        except Exception as ex:
            code_ = getattr(ex, 'code', None)
            if code_ in (500, 502, 504) or 'timed out' in str(ex):
                if depth >= 3: raise
                print(f'  {code}: too big ({ex}), asking in quarters', flush=True)
                mx, my = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
                return [r for q in [(box[0], box[1], mx, my), (mx, box[1], box[2], my), (box[0], my, mx, box[3]), (mx, my, box[2], box[3])]
                        for r in ask(code, tuple(round(x, 4) for x in q), depth + 1)]
            if i == 3: raise
            wait = int(getattr(ex, 'headers', {}).get('Retry-After', 0) or 0) or 20 * (i + 1)
            print(f'  {code}: {ex}; waiting {wait} s', flush=True); time.sleep(wait)


def flag_query(qids):
    return f'''SELECT ?i (SAMPLE(?g) AS ?gone) (SAMPLE(?s) AS ?settle) (SAMPLE(?r) AS ?ride)
       (GROUP_CONCAT(DISTINCT STRAFTER(STR(?p), "entity/")) AS ?parents) WHERE {{
  VALUES ?i {{ {' '.join('wd:' + q for q in qids)} }}
  OPTIONAL {{ ?i wdt:P576|wdt:P3999 ?g }}
  OPTIONAL {{ ?i wdt:P31/wdt:P279* wd:Q486972 . BIND(1 AS ?s) }}
  OPTIONAL {{ ?i wdt:P31/wdt:P279* wd:Q1144661 . BIND(1 AS ?r) }}
  OPTIONAL {{ ?i wdt:P361+ ?p }}
}} GROUP BY ?i'''


def add_flags(code, items):
    """mark items closed or dissolved (gone), settlements such as old cities (settle), rides (ride), and what they are part of"""
    for k in range(0, len(items), 200):
        part = items[k:k + 200]
        u = 'https://query.wikidata.org/sparql'
        for i in range(4):
            try:
                req = urllib.request.Request(u, data=urllib.parse.urlencode({'query': flag_query([x['qid'] for x in part]), 'format': 'json'}).encode(),
                                             headers={'User-Agent': UA})
                rows = json.load(urllib.request.urlopen(req, timeout=120))['results']['bindings']; break
            except Exception as ex:
                if i == 3: raise
                wait = int(getattr(ex, 'headers', {}).get('Retry-After', 0) or 0) or 20 * (i + 1)
                print(f'  {code}: {ex}; waiting {wait} s', flush=True); time.sleep(wait)
        got = {r['i']['value'].rsplit('/', 1)[-1]: r for r in rows}
        for x in part:
            r = got.get(x['qid'], {}); v = lambda k: r[k]['value'] if k in r else ''
            x['gone'], x['settle'], x['ride'] = bool(v('gone')), bool(v('settle')), bool(v('ride'))
            x['parents'] = v('parents').split()
    return items


def fetch(code, box):
    items, seen = [], set()
    d = {'results': {'bindings': [r for r in ask(code, box) if not (r['i']['value'] in seen or seen.add(r['i']['value']))]}}
    for b in d['results']['bindings']:
        v = lambda k: b[k]['value'] if k in b else ''
        m = re.search(r'Point\(([-\d.]+) ([-\d.]+)\)', v('ll'))
        if not m: continue
        rs = v('roots').split()
        kind = next((w for q, w in ROOTS if q in rs), 'sight')
        items.append({'qid': v('i').rsplit('/', 1)[-1], 'en': v('en'), 'zh': v('zhh') or v('zhc') or v('zh'),
                      'lat': float(m.group(2)), 'lon': float(m.group(1)), 'links': int(v('links') or 0), 'kind': kind})
    add_flags(code, items)
    json.dump(items, open(os.path.join(CACHE, f'wd_places_{code}.json'), 'w'), ensure_ascii=False)
    return items


def compute():
    import pack_meta as PM, places as PL
    D = json.load(open(os.path.join(SRC, 'data_region.json')))
    ex = json.load(open(os.path.join(SRC, 'exits_osm.json'))) if os.path.exists(os.path.join(SRC, 'exits_osm.json')) else {}
    prev = json.load(open(OUT)) if os.path.exists(OUT) else {'places': [], 'enrich': {}}
    out, counts, more = [], {}, {}
    for c in PM.CITIES:
        f = os.path.join(CACHE, f'wd_places_{c}.json')
        if not os.path.exists(f):      # not downloaded (a fresh copy, or Wikidata failed): keep this city's places
            mine = lambda sid: sid.startswith(c + ':')
            kept = [p for p in prev['places'] if mine(p[2])]
            out += kept; counts[c] = len(kept); more.update({k: v for k, v in prev['enrich'].items() if mine(k.split('|')[-1])})
            continue
        st = [s for s in D['stations'] if s.get('city') == c and s.get('kind') != 'rail' and s.get('ll') and not s.get('est')]
        n = max(20, min(80, round(len(st) / 5)))
        city = PM.CITIES[c]   # the city itself (Wikidata gives it a position and an ancient-capital class) is not a place
        items = [i for i in json.load(open(f)) if i['zh'] not in (city['zh'], city['zh'] + '市') and i['en'] != city['en']]
        got = pick_places(items, st, ex, PL.PLACES, n, (city['en'], city['zh']))
        counts[c] = len(got); out += got
        more.update(enrich(items, {s['id']: s for s in st}, ex, PL.PLACES, (city['en'], city['zh'])))
    return out, counts, more


def main():
    import update_check as UC, pack_meta as PM
    mode = sys.argv[1] if len(sys.argv) > 1 else ''
    if mode != '--cached':
        os.makedirs(CACHE, exist_ok=True)
        boxes = UC.boxes()
        for c in PM.CITIES:
            f = os.path.join(CACHE, f'wd_places_{c}.json')
            if os.path.exists(f) and time.time() - os.path.getmtime(f) < 12 * 3600:      # fetched today
                items = json.load(open(f))
                if items and 'parents' not in items[0]:     # downloaded before the flags were asked for
                    try: json.dump(add_flags(c, items), open(f, 'w'), ensure_ascii=False); print(f'{c}: flags added', flush=True)
                    except Exception as ex: print(f'{c}: flags FAILED ({ex})', flush=True)
                continue
            if c not in boxes: continue
            try:
                items = fetch(c, boxes[c]); print(f'{c}: {len(items)} candidates', flush=True)
            except Exception as ex:
                print(f'{c}: FAILED ({ex}); its places are kept as they were', flush=True)
            time.sleep(1)
    if mode == '--fetch-only': return
    out, counts, more = compute()
    json.dump({'places': out, 'enrich': more}, open(OUT, 'w'), ensure_ascii=False, indent=0)
    print('  '.join(f'{c}:{n}' for c, n in counts.items()))
    print(f'{len(out)} places ({sum(1 for p in out if p[4])} with an exit), {len(more)} hand-written places given a walk '
          f'({sum(1 for v in more.values() if v[0])} with an exit) -> source/places_auto.json')


if __name__ == '__main__':
    main()
