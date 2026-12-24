"""Traveller's-eye check of Lin Express place and exit data: what a person searching the app would trip over.

  python3 .claude/skills/lin-express-data-check/scripts/check_data.py            the built data (source/data_region.json)
  python3 .claude/skills/lin-express-data-check/scripts/check_data.py --fresh    what the cached downloads WOULD give
                                                                                 (wd_places / osm_exits compute(), nothing written)
  add --city XA to look at one city, --all to list every example instead of the first few

Exit status 1 when a BLOCKING problem is found (fix before shipping), 0 otherwise. Warnings are listed but don't block.
Run from anywhere inside the repository.
"""
import json, os, re, subprocess, sys
from collections import Counter, defaultdict

ROOT = subprocess.run(['git', 'rev-parse', '--show-toplevel'], capture_output=True, text=True,
                      cwd=os.path.dirname(os.path.abspath(__file__))).stdout.strip()
TOOLS = os.path.join(ROOT, 'source', 'tools'); sys.path.insert(0, TOOLS)
import wd_places as WP          # same_place, simplified: the same rules the data scripts use
import pack_meta as PM

TRAD_OK = {'HK', 'MO'}           # Hong Kong and Macau names are written in traditional characters on purpose
LETTER = re.compile(r'^[A-Z]?\d{0,2}[A-Z]?(/[A-Z]?\d{0,2}[A-Z]?)*$')     # A, B1, 2A, and Hong Kong's B1/B2
args = sys.argv[1:]
FRESH, ALL = '--fresh' in args, '--all' in args
ONLY = args[args.index('--city') + 1] if '--city' in args else None
SHOW = 10 ** 6 if ALL else 6


def city_of(sid): return sid.split(':')[0]


def D_EXITS():
    return json.load(open(os.path.join(ROOT, 'source', 'data_region.json'))).get('exits', {})


def load():
    D = json.load(open(os.path.join(ROOT, 'source', 'data_region.json')))
    st = {s['id']: s for s in D['stations']}
    pa = json.load(open(os.path.join(ROOT, 'source', 'places_auto.json')))
    auto = {(p[0], p[2]) for p in pa['places']}
    if not FRESH:
        return st, [list(p) + [None] * (7 - len(p)) for p in D['places']], auto, D.get('exits', {})
    import osm_exits as OE, places as PL
    out, _, more = WP.compute()
    places = []
    for c in PL.PLACES:
        p = list(c) + [None] * (7 - len(c)); e = more.get(f'{p[0]}|{p[2]}')
        if e: p[4] = p[4] or e[0]; p[6] = e[1]
        places.append(p)
    places += [list(p) for p in out]
    try:
        ox = OE.compute()
        exits = {k: [[e[0], ' · '.join(x for x in (e[1], (e[2] + ' ' + e[3]).strip()) if x) ] for e in v] for k, v in ox.items()}
    except FileNotFoundError as ex:      # entrances or street names not downloaded: check the exits as built
        print(f'(exits not downloaded: {os.path.basename(ex.filename or "")} missing; checking the built exits)\n')
        exits = D_EXITS()
    return st, places, {(p[0], p[2]) for p in out}, exits


def main():
    st, places, auto, exits = load()
    if ONLY: places = [p for p in places if city_of(p[2]) == ONLY]; exits = {k: v for k, v in exits.items() if city_of(k) == ONLY}
    block, warn = defaultdict(list), defaultdict(list)
    names = {c: (m['en'], m['zh']) for c, m in PM.CITIES.items()}
    by_city = defaultdict(list)
    for p in places: by_city[city_of(p[2])].append(p)

    if not ONLY:     # stations: where their line stops (tools/station_pos.py), no two on one spot, no name twice on a line
        import station_pos as SP
        for t in SP.check(SP.region(), json.load(open(SP.OUT))): block['station in the wrong place or with the wrong name (station_pos.py)'].append(t)
    for p in places:
        en, zh, sid, words, ex, tip, m = p[:7]
        c = city_of(sid); is_auto = (en, sid) in auto; tag = f'{en} {zh} → {sid}'
        if sid not in st: block['place at a station that does not exist'].append(tag)
        if not en or re.fullmatch(r'Q\d+', en) or en == zh or not re.search('[A-Za-z]', en):
            block['missing or useless English name'].append(tag)
        if en.startswith('Category:'): block['wiki "Category:" label shown as a name'].append(tag)
        if c not in TRAD_OK and zh and WP.simplified(zh) != zh: block['traditional Chinese characters (search in simplified misses it)'].append(tag)
        if re.search(r'\b(hospital|university)\b', str(words)) and (re.match(r'(?i)(the )?former ', en) or '旧址' in zh):
            block['former hospital or university listed as one'].append(tag)
        if m and m > 1500: block['walk over 1.5 km'].append(f'{tag} ({m} m)')
        if is_auto and re.search(r'\((?:[^)]*\b(?:China|' + re.escape(names.get(c, ('#',))[0]) + r')\b[^)]*)\)|（.*?）|\(\d+\)', en + ' ' + zh):
            warn['bracketed note in the name'].append(tag)
        if is_auto and re.fullmatch(r'[A-Za-z]+', en) and en.lower() in {'square', 'park', 'museum', 'temple', 'tower', 'stadium', 'zoo', 'hospital'}:
            warn['generic one-word name'].append(tag)
        if re.search(r'\b[A-Z]{5,}\b', en): warn['unexplained capital-letter abbreviation'].append(tag)
        if not is_auto and m and m > 1000: warn['hand-written place now says a walk over 1 km (check the Wikidata match)'].append(f'{tag} ({m} m)')
        if re.match(r'(?i)(the )?former |site of ', en) or '旧址' in zh: warn['"former" or ruins site (fine if visitable)'].append(tag)

    for c, ps in by_city.items():           # duplicates: a downloaded place that is the same as another place of the city
        city = names.get(c)
        for i, a in enumerate(ps):
            for b in ps[i + 1:]:
                ia, ib = (a[0], a[2]) in auto, (b[0], b[2]) in auto
                if (ia or ib) and WP.same_place((a[0], a[1]), (b[0], b[1]), city):
                    # a Wikidata copy of a hand-written place can outrank it in search and hide its tip
                    hard = ia != ib or a[2] != b[2]
                    (block if hard else warn)['same place listed twice' + (' (a hand-written place and a Wikidata copy)' if ia != ib else
                                              ' at different stations' if a[2] != b[2] else '')].append(f'{a[0]} {a[1]} → {a[2]}  |  {b[0]} {b[1]} → {b[2]}')

    for sid, es in exits.items():
        if sid not in st: block['exits for a station that does not exist'].append(sid)
        for e in es:
            if not LETTER.match(str(e[0])): block['exit letter that is not a letter/number'].append(f'{sid} {e[0]}')
        bare = [e[0] for e in es if e[1] in ('exit', '')]
        if bare: warn['exit with no direction or street (letter only)'].append(f'{sid} {",".join(bare)}')

    if not ONLY:
        counts = Counter(city_of(p[2]) for p in places)
        few = [f'{c} {counts.get(c, 0)}' for c in PM.CITIES if counts.get(c, 0) < 5]
        if few: warn['cities with under 5 searchable places'].append(', '.join(few))
        nox = [c for c in PM.CITIES if not any(city_of(k) == c for k in exits)]
        if nox: warn['cities with no exit lists'].append(', '.join(nox))

    print(f'# Data check — {"cached downloads (not built)" if FRESH else "built data"}{" — " + ONLY if ONLY else ""}')
    print(f'{len(places)} places ({sum(1 for p in places if (p[0], p[2]) in auto)} from Wikidata), {len(exits)} stations with exits\n')
    for title, d in (('BLOCKING (fix before shipping)', block), ('Warnings (look, decide)', warn)):
        print(f'## {title}: {sum(len(v) for v in d.values())}')
        for k, v in sorted(d.items(), key=lambda x: -len(x[1])):
            print(f'- **{k}** ({len(v)}): ' + '; '.join(v[:SHOW]) + (' …' if len(v) > SHOW else ''))
        print()
    sys.exit(1 if block else 0)


if __name__ == '__main__':
    main()
