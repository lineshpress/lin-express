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
Rules: at least one Wikipedia article (sitelink); a station of the place's own city within 1,500 m, else the place is left out; per city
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


def metres(a, b):
    k = 111000
    return math.hypot((a[0] - b[0]) * k, (a[1] - b[1]) * k * math.cos(math.radians(a[0])))


def pick_places(items, stations, exits, curated, n):
    """[[en, zh, station id, words, exit, None, metres], …] for one city (stations = that city's stations)"""
    ens = {str(c[0]).lower() for c in curated}; zhs = {c[1] for c in curated}
    seen_zh, seen_en, out = set(), set(), []
    for it in sorted(items, key=lambda x: -x['links']):
        en, zh = (it.get('en') or '').strip(), (it.get('zh') or '').strip()
        if not en or not zh or en == zh or re.fullmatch(r'Q\d+', en) or not re.search('[A-Za-z]', en): continue
        if en.lower() in ens or zh in zhs or zh in seen_zh or en.lower() in seen_en: continue
        if re.search(r'(?i)\bstation\b', en) or zh.endswith('站'): continue      # stations are in the app already
        p = (it['lat'], it['lon'])
        d, s = min(((metres(p, s['ll']), s) for s in stations), key=lambda x: x[0], default=(1e9, None))
        if d > MAX_M: continue
        ex = exits.get(s['id'])
        letter = min(ex, key=lambda e: metres(p, (e[4], e[5])))[0] if ex else None
        m = int(round(d / 50) * 50) if d < 1000 else int(round(d / 100) * 100)
        seen_zh.add(zh); seen_en.add(en.lower())
        out.append([en, zh, s['id'], it.get('kind') or 'sight', letter, None, m])
        if len(out) >= n: break
    return out


def enrich(items, stations, exits, curated):
    """hand-written places (places.py) at these stations get the walk, the exit (unless they name one) and Wikidata's
    English name as a search word, from the matching Wikidata place: {"en|station": [exit, metres, extra words]}"""
    out = {}
    for c in curated:
        en, zh, sid = c[0], c[1], c[2]
        if sid not in stations: continue
        hits = [i for i in items if i.get('zh') == zh or (i.get('en') or '').lower() == en.lower()]
        if not hits: continue
        it = max(hits, key=lambda i: i['links']); p = (it['lat'], it['lon'])
        d = metres(p, stations[sid]['ll'])
        if d > MAX_M: continue
        ex = exits.get(sid)
        letter = c[4] if len(c) > 4 and c[4] else (min(ex, key=lambda e: metres(p, (e[4], e[5])))[0] if ex else None)
        alias = it['en'].lower() if it.get('en') and it['en'].lower() != en.lower() else ''
        out[f'{en}|{sid}'] = [letter, int(round(d / 50) * 50) if d < 1000 else int(round(d / 100) * 100), alias]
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
    json.dump(items, open(os.path.join(CACHE, f'wd_places_{code}.json'), 'w'), ensure_ascii=False)
    return items


def compute():
    import pack_meta as PM, places as PL
    D = json.load(open(os.path.join(SRC, 'data_region.json')))
    ex = json.load(open(os.path.join(SRC, 'exits_osm.json'))) if os.path.exists(os.path.join(SRC, 'exits_osm.json')) else {}
    out, counts, more = [], {}, {}
    for c in PM.CITIES:
        f = os.path.join(CACHE, f'wd_places_{c}.json')
        if not os.path.exists(f): continue
        st = [s for s in D['stations'] if s.get('city') == c and s.get('kind') != 'rail' and s.get('ll') and not s.get('est')]
        n = max(20, min(80, round(len(st) / 5)))
        city = PM.CITIES[c]   # the city itself (Wikidata gives it a position and an ancient-capital class) is not a place
        items = [i for i in json.load(open(f)) if i['zh'] not in (city['zh'], city['zh'] + '市') and i['en'] != city['en']]
        got = pick_places(items, st, ex, PL.PLACES, n)
        counts[c] = len(got); out += got
        more.update(enrich(items, {s['id']: s for s in st}, ex, PL.PLACES))
    return out, counts, more


def main():
    import update_check as UC, pack_meta as PM
    mode = sys.argv[1] if len(sys.argv) > 1 else ''
    if mode != '--cached':
        os.makedirs(CACHE, exist_ok=True)
        boxes = UC.boxes()
        for c in PM.CITIES:
            f = os.path.join(CACHE, f'wd_places_{c}.json')
            if c not in boxes or (os.path.exists(f) and time.time() - os.path.getmtime(f) < 12 * 3600): continue   # fetched today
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
