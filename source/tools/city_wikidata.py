"""Download a whole metro system from Wikidata into source/cities/<CODE>.json.

  python3 source/tools/city_wikidata.py CODE SYSTEM_QID [--osm EXTRACT.json] [--keep-unopened] [--cached]

For every line of the system (items whose 'part of' / 'transport network' / 'operator system'
is SYSTEM_QID and that have stations) it takes the stations ('connecting line' = the line), their
Chinese and English names, coordinates, opening date and state of use, and the 'adjacent station'
statements qualified with that line, then:
  - leaves out stations that are under construction or planned, or open after today;
  - puts the stations in order by following the adjacent-station links; stations with no links
    are slotted in where they add the least distance; separate stretches are joined end to end;
  - finds loops (every station has two neighbours) and branches (a station with three or more
    neighbours: the longest path is the main line, each branch becomes its own line, like SZ6B);
  - fills missing coordinates from an OpenStreetMap extract (tools/osm_extract.py) by name.
Writes a report of anything doubtful (long hops, guessed positions, missing names) so a person
can check the result against the official map before the city goes live.

Wikidata content is CC0.
"""
import datetime, json, math, os, re, sys, time, urllib.parse, urllib.request
from pypinyin import lazy_pinyin

SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
UA = 'metro-data-script/1.0 (offline transit guide)'
TODAY = datetime.date.today().isoformat()
OPEN = 'Q55654238'                       # state of use: in use
NOT_OPEN = {'Q12377751', 'Q811683', 'Q30108381', 'Q56557591', 'Q60749766', 'Q2145874'}  # under construction, proposed, planned, …


def cached(name, fn):
    """keep raw answers in source/.cache so a re-run with --cached needs no network"""
    f = os.path.join(SRC, '.cache', name)
    if '--cached' in sys.argv and os.path.exists(f): return json.load(open(f))
    r = fn(); os.makedirs(os.path.dirname(f), exist_ok=True); json.dump(r, open(f, 'w')); return r


PREFIXES = '''PREFIX wd: <http://www.wikidata.org/entity/> PREFIX wdt: <http://www.wikidata.org/prop/direct/>
PREFIX p: <http://www.wikidata.org/prop/> PREFIX ps: <http://www.wikidata.org/prop/statement/>
PREFIX pq: <http://www.wikidata.org/prop/qualifier/> PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
'''
# QLever (a fast copy of Wikidata, updated about weekly) first; Wikidata's own service allows ~1 query a minute here.
LAST = [None]
ENDPOINTS = ['https://qlever.dev/api/wikidata', 'https://query.wikidata.org/sparql']


def sparql(q, tries=40):
    """Ask QLever, then Wikidata. Both limit how much one address may ask (this cloud's address is shared),
    so keep trying for up to about an hour, waiting as long as QLever says to."""
    for i in range(tries):
        wait = 65
        for ep in ENDPOINTS:
            try:
                url = ep + '?' + urllib.parse.urlencode({'query': PREFIXES + q})
                req = urllib.request.Request(url, headers={'User-Agent': UA, 'Accept': 'application/sparql-results+json'})
                r = json.load(urllib.request.urlopen(req, timeout=180))['results']['bindings']
                LAST[0] = ep; return r
            except urllib.error.HTTPError as e:
                body = e.read().decode('utf-8', 'replace') if e.code == 429 else ''
                m = re.search(r'retry in (\d+)s', body)
                if m: wait = min(int(m.group(1)) + 5, 900)        # QLever says how long its budget needs
                print(f'  {ep.split("/")[2]} busy ({e.code})', file=sys.stderr, flush=True)
            except Exception as e:
                print(f'  {ep.split("/")[2]} failed ({str(e)[:60]})', file=sys.stderr, flush=True)
        if i == tries - 1: raise RuntimeError('no SPARQL service answered')
        print(f'  waiting {wait} s', file=sys.stderr, flush=True); time.sleep(wait)


def hav(a, b):
    t = math.pi / 180; dl = (b[0] - a[0]) * t; dn = (b[1] - a[1]) * t
    h = math.sin(dl / 2) ** 2 + math.cos(a[0] * t) * math.cos(b[0] * t) * math.sin(dn / 2) ** 2
    return 2 * 6371 * math.asin(math.sqrt(h))


def q(v): return v['value'].rsplit('/', 1)[-1]


ZH = '(lang(?{0})="zh-cn" || lang(?{0})="zh-hans" || lang(?{0})="zh")'
LINE_Q = '''SELECT ?line ?en ?zh ?zhl ?color ?state ?open ?type ?sen ?szh WHERE {{
 OPTIONAL {{ wd:{s} rdfs:label ?sen FILTER(lang(?sen)="en") }} OPTIONAL {{ wd:{s} rdfs:label ?szh FILTER(lang(?szh)="zh-cn" || lang(?szh)="zh") }}
 {{ ?line wdt:P361 wd:{s} }} UNION {{ ?line wdt:P16 wd:{s} }} UNION {{ ?line wdt:P1192 wd:{s} }}
 FILTER EXISTS {{ ?x wdt:P81 ?line }}
 OPTIONAL {{ ?line rdfs:label ?en FILTER(lang(?en)="en") }}
 OPTIONAL {{ ?line rdfs:label ?zh FILTER {zh} BIND(lang(?zh) AS ?zhl) }}
 OPTIONAL {{ ?line wdt:P465 ?color }} OPTIONAL {{ ?line wdt:P5817 ?state }} OPTIONAL {{ ?line wdt:P1619 ?open }}
 OPTIONAL {{ ?line wdt:P31 ?type }}
}}'''
ST_Q = '''SELECT ?line ?st ?en ?zh ?zhl ?coord ?open ?state ?nb WHERE {{
 {{ ?line wdt:P361 wd:{s} }} UNION {{ ?line wdt:P16 wd:{s} }} UNION {{ ?line wdt:P1192 wd:{s} }}
 ?st wdt:P81 ?line .
 OPTIONAL {{ ?st rdfs:label ?en FILTER(lang(?en)="en") }}
 OPTIONAL {{ ?st rdfs:label ?zh FILTER {zh} BIND(lang(?zh) AS ?zhl) }}
 OPTIONAL {{ ?st wdt:P625 ?coord }} OPTIONAL {{ ?st wdt:P1619 ?open }} OPTIONAL {{ ?st wdt:P5817 ?state }}
 OPTIONAL {{ ?st p:P197 ?a . ?a ps:P197 ?nb ; pq:P81 ?line }}
}}'''
ZPREF = {'zh-cn': 0, 'zh-hans': 1, 'zh': 2}


try:
    from opencc import OpenCC; _T2S = OpenCC('t2s').convert         # pip install opencc-python-reimplemented
except ImportError:
    _T2S = None


def simp(z):
    """A plain 'zh' label can be in traditional characters (呼蘭路): use simplified, as the signs do."""
    return ''.join(c if c == '乾' else _T2S(c) for c in z) if _T2S else z


def pick_zh(cur, val, lang):
    if lang == 'zh': val = simp(val)
    return (val, lang) if cur is None or ZPREF[lang] < ZPREF[cur[1]] else cur


def st_zh(z):
    z = simp(re.sub(r'[（(].*?[）)]', '', z).strip())   # some labels, even zh-cn ones, are in traditional characters
    return z if re.search(r'(火车|客运|汽车|高铁)站$', z) or len(z) <= 2 else re.sub(r'站$', '', z)


def st_en(e, zh):
    if not e: return ' '.join(w.capitalize() for w in [''.join(lazy_pinyin(zh))])
    e = re.sub(r'\s*\((Line [\w ]+|[^()]*(Subway|Metro|Rail Transit|Railway)[^()]*)\)$', '', e.strip())   # Wikipedia-style disambiguators
    e = re.sub(r'\s+[Ss]tat?ion$', '', e.strip())
    e = re.sub(r'\s*\([^()]*\([^()]*\)[^()]*\)$', '', e)                     # "Qu Zhuang (Benchi Nan(S))"
    for a, b in (('Bei', 'North'), ('Nan', 'South'), ('Dong', 'East'), ('Xi', 'West')):
        e = re.sub(r'\s+%s\s*\(%s\)$' % (a, b[0]), ' ' + b, e)             # "Anheqiao Bei (N)" -> "Anheqiao North"
    e = re.sub(r'\s+\(([NSEW])\)$', lambda m: ' ' + {'N': 'North', 'S': 'South', 'E': 'East', 'W': 'West'}[m.group(1)], e)
    e = re.sub(r'\s+Railway$', '', e)
    return e[0].upper() + e[1:]


def line_names(en, zh, sysen, syszh):
    en = (en or '').strip(); zh = (zh or '').strip()
    en = re.sub(r'\s*\(.*\)$', '', en)
    for w in filter(None, [sysen, sysen.replace(' Metro', ''), sysen.replace(' Subway', ''), sysen.replace(' Rail Transit', '')]):
        en = re.sub(r'^' + re.escape(w) + r'\s+', '', en)
    m = re.search(r'(\d+)号线', zh)
    if m and not re.search(r'\d', en): en = 'Line ' + m.group(1)
    if en and en[0].islower(): en = en[0].upper() + en[1:]
    en = re.sub(r'\b(line)$', 'Line', en)
    zs = zh
    for w in filter(None, [syszh, syszh.replace('地铁', ''), syszh.replace('轨道交通', '')]):
        zs = zs.replace(w, '')
    zs = re.sub(r'^(城市)?(地铁|轨道交通|轨交)', '', zs)
    return en or zh, zs or zh


def short_id(code, en, zh, taken):
    m = re.search(r'\b([A-Z]?\d+[A-Z]?)\b', en) or re.search(r'([A-Z]?\d+)号?线', zh)
    base = m.group(1) if m else ''.join(p[0] for p in lazy_pinyin(re.sub(r'线$', '', zh))).upper()[:3]
    i = code + base; n = 2
    while i in taken: i = code + base + chr(64 + n); n += 1   # e.g. a second "Line 1" (suburban) becomes …1B
    return i


DEPOT = re.compile(r'(车辆段|停车场|停车段|车场|基地|维修中心|检修段)$')


def order(nodes, adj, ll):
    """Return (paths, loop): main path first, then branches (each starting at its junction)."""
    order.joins = []
    nodes = set(nodes)
    adj = {n: {m for m in adj.get(n, ()) if m in nodes and m != n} for n in nodes}
    for n in list(adj):
        for m in adj[n]: adj[m].add(n)
    linked = sorted(n for n in nodes if adj[n])       # sorted everywhere: the same answer on every run
    # connected stretches
    comps, seen = [], set()
    for n in linked:
        if n in seen: continue
        stack, c = [n], []
        seen.add(n)
        while stack:
            x = stack.pop(); c.append(x)
            for y in sorted(adj[x]):
                if y not in seen: seen.add(y); stack.append(y)
        comps.append(c)
    if len(comps) == 1 and all(len(adj[n]) == 2 for n in comps[0]) and len(comps[0]) > 3:
        c = comps[0]; path = [min(c)]; prev = None
        while True:
            nx = sorted(y for y in adj[path[-1]] if y != prev)
            if nx[0] == path[0] or len(path) > len(c): break
            prev = path[-1]; path.append(nx[0])
        return [path], True, []

    def far(start, allowed):
        dist = {start: 0}; par = {start: None}; queue = [start]
        for x in queue:
            for y in sorted(adj[x]):
                if y in allowed and y not in dist: dist[y] = dist[x] + 1; par[y] = x; queue.append(y)
        end = max(sorted(dist), key=dist.get); p = [end]
        while par[p[-1]] is not None: p.append(par[p[-1]])
        return p
    pieces, branches = [], []
    for c in comps:
        cs = set(c); a = far(min(c), cs)[0]; main = far(a, cs)[::-1]
        if main[0] > main[-1]: main = main[::-1]          # a fixed direction
        pieces.append(main)
        rest = cs - set(main)
        while rest:                                   # branches hang off the main path
            first = min(rest); comp = {first}; stack = [first]
            while stack:
                x = stack.pop()
                for y in sorted(adj[x]):
                    if y in rest and y not in comp: comp.add(y); stack.append(y)
            att = sorted((m, y) for y in comp for m in adj[y] if m not in rest)
            if not att: rest -= comp; continue
            j, start = att[0]
            br = far(start, comp)[::-1]               # from the station next to the junction outwards
            rest -= set(br)
            if len(br) < 2:                           # a one-station "branch" is usually a stray link
                for x in br: adj[x] = set()
                continue
            branches.append([j] + br)
    # join stretches end to end, nearest ends first
    pieces.sort(key=lambda p: (-len(p), p[0]))
    path = pieces[0] if pieces else []
    gaps, joins = [], []
    for p in pieces[1:]:
        if not all(x in ll for x in (path[0], path[-1], p[0], p[-1])): path += p; gaps.append(p[0]); continue
        opts = [(hav(ll[path[-1]], ll[p[0]]), path + p), (hav(ll[path[-1]], ll[p[-1]]), path + p[::-1]),
                (hav(ll[p[-1]], ll[path[0]]), p + path), (hav(ll[p[0]], ll[path[0]]), p[::-1] + path)]
        d, path = min(opts, key=lambda o: o[0]); gaps.append(p[0]); joins.append((p[0], p[-1], d))
    # stations with no links: slot in where they add the least distance
    for n in sorted(n for n in nodes if not adj[n]):
        if n not in ll or len(path) < 1: continue
        best = None
        for i in range(len(path) + 1):
            a = ll.get(path[i - 1]) if i > 0 else None; b = ll.get(path[i]) if i < len(path) else None
            cost = (hav(a, ll[n]) if a else 0) + (hav(ll[n], b) if b else 0) - (hav(a, b) if a and b else 0)
            if best is None or cost < best[0]: best = (cost, i)
        path.insert(best[1], n); gaps.append(n); joins.append((n, n, best[0]))
    order.joins = joins
    return [path] + branches, False, gaps


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    code, sysq = args[0], args[1]
    osm = {}
    if '--osm' in sys.argv:
        for r in json.load(open(sys.argv[sys.argv.index('--osm') + 1])):
            if r.get('name'): osm.setdefault(st_zh(r['name']), []).append(r)
    # railway-station stops keep their 站 (火车南站, 成都东客站, 北京南站): trust OSM's station name when it has one
    osmst = {simp(re.sub(r'[（(].*?[）)]', '', r['name']).strip()) for v in osm.values() for r in v if r['class'] in ('subway_station', 'station')}
    def name_of(raw):
        z = st_zh(raw)
        rail = re.search(r'[东南西北客]$', z) or (syszh and syszh.startswith(z))   # 北京站: the city's own name
        return z + '站' if rail and z + '站' in osmst and z not in osmst else z
    keep = '--keep-unopened' in sys.argv
    sysen = syszh = ''
    lines = {}
    for b in cached(f'wd_{code}_lines.json', lambda: sparql(LINE_Q.format(s=sysq, zh=ZH.format('zh')))):
        L = lines.setdefault(q(b['line']), dict(qid=q(b['line']), en=None, zh=None, color=None, state=set(), open=None))
        if 'en' in b: L['en'] = b['en']['value']
        if 'zh' in b: L['zh'] = pick_zh(L['zh'], b['zh']['value'], b['zhl']['value'])
        if 'color' in b: L['color'] = b['color']['value']
        if 'state' in b: L['state'].add(q(b['state']))
        if 'open' in b: L['open'] = b['open']['value'][:10]
        if 'sen' in b: sysen = b['sen']['value']
        if 'szh' in b: syszh = b['szh']['value']
    report = []
    def stq():
        if LAST[0] and 'wikidata.org' in LAST[0]: time.sleep(61)   # Wikidata's own service: about one heavy query a minute
        return sparql(ST_Q.format(s=sysq, zh=ZH.format('zh')))
    rows = cached(f'wd_{code}_stations.json', stq)
    S = {}
    for b in rows:
        s = S.setdefault(q(b['st']), dict(qid=q(b['st']), en=None, zh=None, ll=None, open=None, state=set(), lines=set(), nb={}))
        s['lines'].add(q(b['line']))
        if 'en' in b: s['en'] = b['en']['value']
        if 'zh' in b: s['zh'] = pick_zh(s['zh'], b['zh']['value'], b['zhl']['value'])
        if 'coord' in b:
            m = re.match(r'Point\(([-\d.]+) ([-\d.]+)\)', b['coord']['value'])
            if m: s['ll'] = [round(float(m.group(2)), 6), round(float(m.group(1)), 6)]
        if 'open' in b: s['open'] = b['open']['value'][:10]
        if 'state' in b: s['state'].add(q(b['state']))
        if 'nb' in b: s['nb'].setdefault(q(b['line']), set()).add(q(b['nb']))

    def is_open(x):
        if x.get('open') and x['open'] > TODAY: return False
        return not x['state'] or OPEN in x['state']   # any other state (under construction or reconstruction, built
                                                       # but not in use, closed, decommissioned, …) is not open
    out, taken = [], set()
    for lq, L in sorted(lines.items(), key=lambda kv: (int(re.search(r'\d+', kv[1]['en'] or '') .group()) if re.search(r'\d+', kv[1]['en'] or '') else 999, kv[1]['en'] or '')):
        en, zh = line_names(L['en'], L['zh'][0] if L['zh'] else '', sysen, syszh)
        if not keep and not is_open(L): report.append(f'skip {en} ({zh}): not open'); continue
        allm = [s for s in S.values() if lq in s['lines'] and not (s['zh'] and DEPOT.search(st_zh(s['zh'][0])))]
        mem = [s for s in allm if keep or is_open(s)]
        dropped = [s for s in allm if not (keep or is_open(s))]
        adj = {s['qid']: set(s['nb'].get(lq, set())) for s in allm}
        for s in allm:                                   # make links two-way
            for n in list(adj[s['qid']]):
                if n in adj: adj[n].add(s['qid'])
        shut = {s['qid'] for s in dropped}
        for s in dropped:   # a single station that isn't open yet: join its two neighbours. Two or more in a row are
            nb = [n for n in adj.pop(s['qid'], ()) if n in adj]   # a stretch that isn't open, so leave the gap
            for n in nb: adj[n].discard(s['qid'])
            if len(nb) == 2 and not (set(nb) & shut): adj[nb[0]].add(nb[1]); adj[nb[1]].add(nb[0])
        if len(mem) < 2: report.append(f'skip {en} ({zh}): {len(mem)} open stations'); continue
        for s in mem:
            if not s['zh']: report.append(f'{en}: {s["qid"]} has no Chinese name'); continue
            z = st_zh(s['zh'][0])
            if not s['ll'] and z in osm:
                c = sorted(osm[z], key=lambda r: {'subway_station': 0, 'railway_station': 0, 'halt': 1, 'station': 1, 'platform': 2}.get(r['class'], 3))[0]
                s['ll'] = [round(c['lat'], 6), round(c['lon'], 6)]; s['llsrc'] = 'osm'
        mem = [s for s in mem if s['zh']]
        ll = {s['qid']: s['ll'] for s in mem if s['ll']}
        adj = {k: {n for n in v if n in ll or n in {s['qid'] for s in mem}} for k, v in adj.items() if k in {s['qid'] for s in mem}}
        paths, loop, gaps = order([s['qid'] for s in mem], adj, ll)
        by = {s['qid']: s for s in mem}
        if gaps: report.append(f'{en}: placed by position, check order near ' + ', '.join(st_zh(by[g]['zh'][0]) for g in gaps))
        for a, z, d in getattr(order, 'joins', []):
            nm = lambda x: st_zh(by[x]['zh'][0])
            ol = by[a].get('open') or ''
            if a == z: report.append(f'  CHECK {en}: {nm(a)} has no links on this line' + (f' (opened {ol[:4]}: a future interchange?)' if ol and ol[:4] < (L.get('open') or '')[:4] else ''))
            else: report.append(f'  CHECK {en}: separate stretch {nm(a)}…{nm(z)} joined on by position ({d:.1f} km): is it open, and is it this line?')
        if dropped: report.append(f'{en}: left out (not open) ' + ', '.join(st_zh(s['zh'][0]) if s['zh'] else s['qid'] for s in dropped))
        lid = short_id(code, en, zh, taken); taken.add(lid)
        for k, p in enumerate(paths):
            st = [dict(zh=name_of(by[x]['zh'][0]), en=st_en(by[x]['en'], st_zh(by[x]['zh'][0])), q=x,
                       **({'ll': by[x]['ll']} if by[x]['ll'] else {}), **({'llsrc': 'osm'} if by[x].get('llsrc') else {})) for x in p]
            missing = [s['zh'] for s in st if 'll' not in s]
            if missing: report.append(f'{en}: no position for ' + ', '.join(missing))
            hops = [(st[i]['zh'], st[i + 1]['zh'], hav(st[i]['ll'], st[i + 1]['ll'])) for i in range(len(st) - 1) if 'll' in st[i] and 'll' in st[i + 1]]
            for a, b, d in hops:
                if d > 7: report.append(f'{en}: long hop {a} – {b} {d:.1f} km')
            item = dict(id=lid if k == 0 else lid + 'B' * k, name=en if k == 0 else f'{en} (branch to {st[-1]["en"]})', zh=zh,
                        color='#' + (L['color'] or '888888').lower(), q=lq, st=st)
            if loop: item['loop'] = True
            if k: item['note'] = f'Some {en} trains run to {st[-1]["en"]} ({st[-1]["zh"]}), others along the main line: check the 往 sign.'
            out.append(item)
            report.append(f'{item["id"]} {item["name"]}: {len(st)} stations{" (loop)" if loop else ""}, {sum(h[2] for h in hops):.1f} km')
    os.makedirs(os.path.join(SRC, 'cities'), exist_ok=True)
    res = dict(code=code, system=sysq, system_en=sysen, system_zh=syszh, fetched=TODAY, lines=out, report=report)
    json.dump(res, open(os.path.join(SRC, 'cities', code + '.json'), 'w'), ensure_ascii=False, indent=1)
    print('\n'.join(report))


if __name__ == '__main__':
    main()
