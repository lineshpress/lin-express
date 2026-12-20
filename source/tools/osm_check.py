"""Check a city's lines, as built (Wikidata + the fixes in pack_meta), against OpenStreetMap's routes.

  python3 source/tools/osm_check.py CODE

Needs source/.cache/osm_routes.json (tools/osm_routes.py) and source/.cache/osm_CODE.json
(tools/osm_extract.py, run by add_city.py), which gives the stop names. For each of our lines it finds
the OSM route that shares the most stations and reports:
  - stations OSM has on that line that we don't, and ours that OSM doesn't;
  - neighbours on our line that are not neighbours on OSM's (wrong order, or a gap joined up);
and lists OSM routes in the city that match none of our lines (a missing line?).
Nothing is changed: corrections still go in pack_meta.CITIES[CODE]['fix'].
"""
import json, os, re, sys
T = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, T)
SRC = os.path.join(T, '..'); CACHE = os.path.join(SRC, '.cache')


def norm(z):
    z = re.sub(r'[（(].*?[）)]', '', z or '').strip()
    z = re.sub(r'(地铁站|轨道站|站台|站)$', '', z)       # compare without 站 (江津高铁站 = 江津高铁)
    return z.replace('・', '·').replace(' ', '')


def osm_lines(code):
    ext = json.load(open(os.path.join(CACHE, f'osm_{code}.json')))
    name = {}
    for s in ext:
        if s.get('osm') and s.get('name'): name[s['osm']] = norm(s['name'])
    out = []
    for r in json.load(open(os.path.join(CACHE, 'osm_routes.json')))['routes']:
        if r['tags'].get('route') not in ('subway', 'light_rail', 'monorail', 'tram'): continue
        stops = [m for m in r['members'] if m[0] in 'nw' and (m[2].startswith('stop') or m[2].startswith('platform'))]
        if not stops: continue
        seq = []
        for t, i, role in stops:
            z = name.get(f'{t}{i}')
            if z and not z.isdigit() and (not seq or seq[-1] != z): seq.append(z)
        found = sum(1 for t, i, _ in stops if f'{t}{i}' in name)
        if len(seq) >= 2 and found >= 0.5 * len(stops):                     # mostly inside this city
            out.append(dict(id=r['id'], name=r['tags'].get('name', ''), ref=r['tags'].get('ref', ''), st=seq,
                            unnamed=len({(t, i) for t, i, role in stops if role.startswith('stop')} - {(t, i) for t, i, role in stops if f'{t}{i}' in name})))
    return out


def ours_for(code):
    """our lines in a city as built (data_region.json, fixes applied), else a new city's raw download"""
    f = os.path.join(SRC, 'data_region.json')
    if os.path.exists(f):
        D = json.load(open(f)); zh = {s['id']: s['zh'] for s in D['stations']}
        ls = [dict(id=l['id'], name=l['name'], loop=l.get('loop'), st=[dict(zh=zh[i]) for i in l['st']])
              for l in D['lines'] if l['city'] == code and l.get('kind') not in ('rail', 'bus')]
        if ls: return ls
    ours = json.load(open(os.path.join(SRC, 'cities', code + '.json')))['lines']
    f = os.path.join(SRC, 'cities', code + '.osm.json')
    if os.path.exists(f): ours += json.load(open(f))['lines']
    return ours


def compare(code):
    """-> (report lines, findings). Each finding is one difference: [kind, line or route, detail]"""
    ours = ours_for(code)
    routes = osm_lines(code)
    used = set(); report = []; found = []
    for L in ours:
        st = [norm(s['zh']) for s in L['st']]; S = set(st)
        best = max(routes, key=lambda r: (len(S & set(r['st'])), -abs(len(set(r['st'])) - len(S))), default=None)
        if not best or len(S & set(best['st'])) < max(2, 0.5 * min(len(S), len(set(best['st'])))):
            report.append(f'{L["id"]} {L["name"]}: no matching OSM route'); found.append(['nomatch', L['id'], L['name']]); continue
        # every OSM route of the same line (both directions, branch services) counts for adjacency
        same = [r for r in routes if r['ref'] == best['ref'] and r['ref'] and len(S & set(r['st'])) >= 2] or [best]
        used.update(r['id'] for r in same)
        O = set().union(*(set(r['st']) for r in same))
        adj = set()
        for r in same:
            for a, b in zip(r['st'], r['st'][1:]): adj |= {(a, b), (b, a)}
        miss = [z for z in best['st'] if z not in S]
        extra = [z for z in st if z not in O]
        both = [z for z in st if z in O]
        bad = [(a, b) for a, b in zip(both, both[1:]) if (a, b) not in adj and not L.get('loop')]
        # neighbours in "both" may legitimately be apart on OSM when OSM has a station we lack in between
        bad = [(a, b) for a, b in bad if not any((a, m) in adj and (m, b) in adj for m in O - S)]
        msg = []
        if miss and len(miss) < len(st):    # (a branch matched to a whole service: skip)
            msg.append('OSM also has ' + ', '.join(miss)); found += [['also', L['id'], z] for z in miss]
        if extra:
            msg.append('only we have ' + ', '.join(extra) + (f' (OSM has {best["unnamed"]} stops with no name in the extract)' if best['unnamed'] else ''))
            found += [['only', L['id'], z] for z in extra]
        if bad:
            msg.append('not next to each other on OSM: ' + '; '.join(f'{a}–{b}' for a, b in bad[:6])); found += [['order', L['id'], f'{a}–{b}'] for a, b in bad]
        report.append(f'{L["id"]} {L["name"]} ↔ OSM “{best["name"]}”: ' + (' | '.join(msg) if msg else 'same'))
    every = [{norm(s['zh']) for s in L['st']} for L in ours]
    f = os.path.join(SRC, 'data_region.json')
    if os.path.exists(f):         # lines of every city: the area around a city also takes in its neighbours' lines
        D = json.load(open(f)); zh = {s['id']: norm(s['zh']) for s in D['stations']}
        every += [{zh[i] for i in l['st']} for l in D['lines']]
    for r in routes:              # the other direction, or a through service, of a line we have
        if any(len(set(r['st']) & S) >= 0.8 * len(set(r['st'])) for S in every): used.add(r['id'])
    left = {}
    for r in routes:
        if r['id'] not in used and len(r['st']) >= 4: left.setdefault(r['ref'] or r['name'], r)
    for k, r in left.items():
        report.append(f'OSM route not matched: “{r["name"]}” ({len(r["st"])} stops: {r["st"][0]} … {r["st"][-1]})')
        found.append(['route', r['name'] or k, f'{len(r["st"])} stops: {r["st"][0]} … {r["st"][-1]}'])
    return report, found


def main():
    print('\n'.join(compare(sys.argv[1])[0]))


if __name__ == '__main__':
    main()
