"""Find what has changed since the last review: new lines, new or closed stations, new metro systems,
and newer system maps. Nothing in the app is changed: the report says what to look at.

  python3 source/tools/update_check.py             download the latest OpenStreetMap data and map gallery, then report
  python3 source/tools/update_check.py --cached    report from the data already downloaded
  python3 source/tools/update_check.py --accept    record what is found now as known (after reviewing and fixing). Every difference needs a reason:
                                                   new ones are put under "why" → "?" in update_known.json; move each to a reason, or the app can’t be shipped

Report: source/.cache/update_report.md (also printed). Known findings: source/update_known.json (committed).

How it works
  1. OpenStreetMap routes (tools/osm_routes.py, the weekly planet file) and stop names for every city, in one
     pass (tools/osm_extract.py --boxes, from Overture's monthly OSM extract).
  2. tools/osm_check.py compares each city's lines, as built, with OSM's routes. Every difference is one finding.
     Many are known and harmless (OSM spelling, a stop OSM lacks); those were accepted after review and are
     stored, so the report lists only findings that are new since then, and known ones that went away.
  3. Metro, light-rail and tram networks in OSM that belong to none of our cities (a city opening its first line).
  4. The Rail Map Painter gallery: maps updated since ours were made, and maps for cities that had none.
  5. Station exits (tools/osm_exits.py) and places (tools/wd_places.py) for the downloadable cities: how many would
     change if they were made again from the new downloads.
  6. Is every line and station really in use? tools/line_status.py reads the Chinese Wikipedia page of every line and railway
     station again. What it finds needs an answer in source/line_status.json (see its first lines).
Typical next steps: a city from OSM (pack_meta source='osm') is rebuilt with tools/osm_city.py CODE; others get
a fix in pack_meta.CITIES[CODE]['fix'] or are rebuilt with tools/add_city.py CODE. Then build, test, and
run this with --cached --accept.
"""
import datetime, json, os, re, subprocess, sys
T = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, T)
SRC = os.path.join(T, '..'); CACHE = os.path.join(SRC, '.cache')
KNOWN = os.path.join(SRC, 'update_known.json')
GALLERY = os.path.join(CACHE, 'rmp-gallery')
import pack_meta as PM, osm_check as OC, rmp_maps as RM, line_status as LS

BUILT_IN = {'GZ': 'Guangzhou', 'SZ': 'Shenzhen', 'FS': 'Foshan', 'DG': 'Dongguan', 'HK': 'Hong Kong', 'MO': 'Macau'}
CITIES = {**BUILT_IN, **{c: m['en'] for c, m in PM.CITIES.items()}}
OURS_ZH = [m['zh'] for m in PM.CITIES.values()] + ['广州', '深圳', '佛山', '东莞', '香港', '港铁', '澳门', '澳門', '广佛', '珠三角', '大湾区']
NO_GALLERY_MAP = {'GZ', 'SZ', 'MO'}     # official (Shenzhen) or kept after comparing (Guangzhou, Macau)


def run(*a):
    subprocess.run([sys.executable, *a], check=True)


def boxes():
    """each city's area: its stations (strays over ~150 km from the middle left out) plus 5 km"""
    D = json.load(open(os.path.join(SRC, 'data_region.json')))
    out = {}
    for c in CITIES:
        ll = [s['ll'] for s in D['stations'] if s.get('city') == c and s.get('kind') != 'rail' and s.get('ll') and not s.get('est')]
        if not ll: continue
        m = sorted(x[0] for x in ll)[len(ll) // 2], sorted(x[1] for x in ll)[len(ll) // 2]
        ll = [x for x in ll if abs(x[0] - m[0]) < 1.4 and abs(x[1] - m[1]) < 1.6]
        la = sorted(x[0] for x in ll); lo = sorted(x[1] for x in ll)
        out[c] = [round(lo[0] - 0.06, 3), round(la[0] - 0.05, 3), round(lo[-1] + 0.06, 3), round(la[-1] + 0.05, 3)]
    return out


def fetch():
    print('1/5 OpenStreetMap routes (weekly planet file)…', flush=True)
    run(os.path.join(T, 'osm_routes.py'))
    print('2/5 stop names for every city (Overture extract of OpenStreetMap)…', flush=True)
    f = os.path.join(CACHE, 'update_boxes.json'); json.dump(boxes(), open(f, 'w'))
    run(os.path.join(T, 'osm_extract.py'), '--boxes', f)
    print('3/5 station exits and places (OpenStreetMap entrances, Wikidata)…', flush=True)
    fetch_exits_places()
    print('4/5 Rail Map Painter gallery…', flush=True)
    g = ['git', '-c', 'gc.auto=0', '-c', 'maintenance.auto=0']
    if os.path.isdir(os.path.join(GALLERY, '.git')):
        subprocess.run(g + ['fetch', '-q', '--depth', '1', 'origin', 'main'], cwd=GALLERY, check=True)
        subprocess.run(g + ['reset', '-q', '--soft', 'FETCH_HEAD'], cwd=GALLERY, check=True)
    else:
        subprocess.run(g + ['clone', '-q', '--depth', '1', '--filter=blob:none', '--no-checkout',
                            'https://github.com/railmapgen/rmp-gallery.git', GALLERY], check=True)
    print('5/5 is every line running? (Chinese Wikipedia)…', flush=True)
    LS.fetch()


def networks():
    """mainland metro / light-rail / tram networks in OSM's routes (simplified 铁轨电线 in the name, no kana)"""
    out = {}
    for r in json.load(open(os.path.join(CACHE, 'osm_routes.json')))['routes']:
        t = r['tags']
        if t.get('route') not in ('subway', 'light_rail', 'monorail', 'tram'): continue
        n = t.get('network') or re.sub(r'\d*号?线.*$', '', t.get('name', ''))
        txt = n + t.get('name', '') + t.get('operator', '')
        if not re.search('[铁轨电线]', txt) or re.search('[\u3040-\u30ff]', txt) or not n: continue
        out.setdefault(n, set()).add(t.get('name', ''))
    return {k: sorted(v) for k, v in out.items()}


def gallery_maps():
    """{gallery name: last update (ms)} for every real-world map in the gallery"""
    g = ['git', '-c', 'gc.auto=0', '-c', 'maintenance.auto=0']
    ls = subprocess.run(g + ['ls-tree', '-r', '--name-only', 'HEAD', 'public/resources/metadata'], cwd=GALLERY,
                        capture_output=True, text=True, check=True).stdout.split()
    names = sorted({os.path.basename(p)[:-5] for p in ls if p.endswith('.json')})
    want = sorted({g2 for g2, _ in RM.MAPS.values()} | {n for n in names if re.fullmatch(r'[a-z_]+', n)})
    subprocess.run(g + ['checkout', '-q', 'HEAD', '--'] + [f'public/resources/metadata/{n}.json' for n in want if n in names],
                   cwd=GALLERY, check=True)
    out = {}
    for n in want:
        f = os.path.join(GALLERY, 'public/resources/metadata', n + '.json')
        if os.path.exists(f):
            m = json.load(open(f))
            out[n] = dict(t=max((h.get('time', 0) for h in m.get('updateHistory') or []), default=0),
                          en=(m.get('name') or {}).get('en', n), why=((m.get('updateHistory') or [{}])[-1].get('reason') or '')[:140])
    return out


WORDS = {'route': 'OSM has a line we don’t have', 'also': 'OSM has a station we don’t have', 'only': 'We have a station OSM doesn’t',
         'order': 'Not next to each other on OSM (a new station in between?)', 'nomatch': 'No OSM route matches our line'}


EXITS_FAILED = []


def fetch_exits_places():
    """download exits and places; a failure is noted in the report and the rest of the check carries on"""
    for f in ('osm_exits.py', 'wd_places.py'):
        try:
            run(os.path.join(T, f), '--fetch-only')
        except Exception as ex:
            print(f'  {f} failed ({ex}); the last downloads are kept', flush=True); EXITS_FAILED.append(f)
    return not EXITS_FAILED


def exits_places():
    """(stations whose exits or step-free marks would change, places added, places left out, places whose exit, walk or extra
    search words would change) if remade from the downloads"""
    import osm_exits as OE, wd_places as WP
    try:
        old_x = json.load(open(OE.OUT)); new_x = OE.compute()
        old_s = json.load(open(OE.STEP)) if os.path.exists(OE.STEP) else {}; new_s = OE.step_flags()
        xc = sum(1 for k in set(old_x) | set(new_x) | set(old_s) | set(new_s) if old_x.get(k) != new_x.get(k) or old_s.get(k) != new_s.get(k))
        old = json.load(open(WP.OUT)); new_p, _, new_e = WP.compute()
        op = {tuple(p[:3]): p for p in old['places']}; np_ = {tuple(p[:3]): p for p in new_p}
        changed = sum(1 for k in op.keys() & np_.keys() if list(op[k]) != list(np_[k]))
        changed += sum(1 for k in set(old['enrich']) | set(new_e) if old['enrich'].get(k) != new_e.get(k))
        return xc, len(np_.keys() - op.keys()), len(op.keys() - np_.keys()), changed
    except FileNotFoundError:
        return 0, 0, 0, 0


def main():
    cached, accept = '--cached' in sys.argv, '--accept' in sys.argv
    if not cached and not accept: fetch()
    known = json.load(open(KNOWN)) if os.path.exists(KNOWN) else {}
    now = dict(cities={}, networks={}, maps={})
    for c in CITIES:
        if os.path.exists(os.path.join(CACHE, f'osm_{c}.json')):
            now['cities'][c] = OC.compare(c)[1]
    now['networks'] = networks()
    if os.path.isdir(GALLERY): now['maps'] = gallery_maps()
    src = json.load(open(os.path.join(CACHE, 'osm_routes.json'))).get('source', '')
    if accept:
        now = dict(checked=datetime.date.today().isoformat(), osm=src, why=LS.keep(known.get('why', {}), now['cities']), **now)
        json.dump(now, open(KNOWN, 'w'), ensure_ascii=False, indent=0)
        print(f'Recorded {sum(map(len, now["cities"].values()))} known findings for {len(now["cities"])} cities, '
              f'{len(now["networks"])} networks and {len(now["maps"])} maps in source/update_known.json')
        if os.path.exists(LS.PAGES): LS.look_again(accept=True)
        if '?' in now['why']: print(f'{len(now["why"]["?"])} of them need a reason: in update_known.json, move each from "why" → "?" to a reason'); sys.exit(1)
        return
    K = known.get('cities', {})
    lines = {}
    D = json.load(open(os.path.join(SRC, 'data_region.json')))
    for l in D['lines']: lines[l['id']] = l['name']
    md = [f'# Lin Express update check — {datetime.date.today().isoformat()}', '',
          f'OpenStreetMap data: {src or "?"}. Compared with the last accepted check: {known.get("checked", "never")} ({known.get("osm", "?")}).', '']
    n_new = 0; body = []
    for c, f in now['cities'].items():
        old = [tuple(x) for x in K.get(c, [])]; cur = [tuple(x) for x in f]
        new = [x for x in cur if x not in old]; gone = [x for x in old if x not in cur]
        if not new and not gone: continue
        n_new += len(new)
        src_c = (PM.CITIES.get(c) or {}).get('source') or 'built in'
        body += [f'## {CITIES[c]} ({c}) — {len(new)} new, {len(gone)} gone', f'_source: {src_c}_', '']
        for kind in ('route', 'also', 'only', 'order', 'nomatch'):
            xs = [x for x in new if x[0] == kind]
            if xs: body.append(f'- **{WORDS[kind]}:** ' + '; '.join(f'{lines.get(x[1], x[1])}: {x[2]}' if kind != 'route' else f'{x[1]} ({x[2]})' for x in xs))
        if gone: body.append('- Known differences that went away (fixed on either side): ' + '; '.join(f'{lines.get(x[1], x[1])}: {x[2]}' for x in gone))
        body.append('')
    missing = [c for c in CITIES if c not in now['cities']]
    if missing: body += ['## Not checked', 'No OpenStreetMap stops for: ' + ', '.join(missing), '']
    kn = known.get('networks', {})
    newnet = {k: v for k, v in now['networks'].items() if k not in kn and not any(z in k for z in OURS_ZH)}
    if newnet:
        body += ['## Networks in OpenStreetMap that are new since the last check', '_A city opening its first metro or tram line? (Taiwan is left out of Lin Express.)_', '']
        body += [f'- {k}: ' + ', '.join(v[:4]) for k, v in newnet.items()] + ['']
    km = known.get('maps', {})
    upd = [(c, g) for c, (g, _) in RM.MAPS.items() if g in now['maps'] and km.get(g) and now['maps'][g]['t'] > km[g]['t']]
    fresh = [g for g in now['maps'] if g not in km and km]
    if upd or fresh:
        body += ['## System maps', '']
        body += [f'- Newer map for {CITIES[c]}: “{now["maps"][g]["why"]}” — run tools/rmp_maps.py' for c, g in upd]
        body += [f'- New in the gallery: {now["maps"][g]["en"]} ({g})' for g in fresh]
        body.append('')
    xc, pa, pg, pc = exits_places()
    if EXITS_FAILED:
        body += ['## Station exits and places', f'- Download failed ({", ".join(EXITS_FAILED)}); the last downloads were used. Try again next month.', '']
    if xc or pa or pg or pc:
        body += ['## Station exits and places', f'- {xc} station(s) would get different exits, {pa} place(s) would be added, {pg} left out '
                 f'and {pc} would get a different exit, walk or search word.',
                 '- To apply: `python3 source/tools/osm_exits.py --cached` and `python3 source/tools/wd_places.py --cached`, then build and test.', '']
    if os.path.exists(LS.PAGES): LS.look_again()
    st = LS.check(say=lambda *a: None)
    if st:
        body += ['## Lines and stations: is it running, is it open?', '_Look each up, put the app right, then answer it in source/line_status.json (tools/line_status.py explains how)._', ''] + [f'- {x}' for x in st] + ['']
    body += ['## By hand, every month', '- Search the news for trams, Sky Shuttles and trackless trams that stopped (停运, 暂停运营): Wikipedia is often late with these. '
             'Lines without a page of their own (see "lines" in line_status.json) are only confirmed this way.', '']
    md.append(f'**{n_new} new findings**, {len(st)} lines or stations without proof, {len(newnet)} new networks, {len(upd)} updated maps, {len(fresh)} new gallery maps, '
              f'{xc + pa + pg + pc} exit/place changes.')
    md += [''] + body + ['---', 'After reviewing and fixing: build, test, then `python3 source/tools/update_check.py --cached --accept`.']
    out = '\n'.join(md)
    open(os.path.join(CACHE, 'update_report.md'), 'w').write(out)
    print(out)


if __name__ == '__main__':
    main()
