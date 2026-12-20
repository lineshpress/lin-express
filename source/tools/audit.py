"""Network audit: finds stations that cannot be reached and other signs of broken data.

  python3 source/tools/audit.py            report for every download combination

Checks, with the data as the app loads it (built-in data + packs):
  1. built-in only: every station reachable from Guangzhou
  2. each city pack on its own: every station of the city reachable from its busiest station
  3. trains pack only, and each city + trains: every railway station and city reachable from Guangzhou
  4. everything downloaded: one connected network (apart from cities with no rail link)
  5. neighbouring stops on a line far apart (a wrong position), lines with a repeated stop
"""
import json, math, os, sys
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
base = json.load(open(os.path.join(R, 'source', 'data_base.json')))
IDX = base['packs']
PK = {c: json.load(open(os.path.join(R, 'packs', c + '.json'))) for c in list(IDX['cities']) + list(IDX['rail'])}

def hav(a, b):
    p = math.radians; d1, d2 = p(b[0] - a[0]), p(b[1] - a[1])
    return 12742 * math.asin(math.sqrt(math.sin(d1 / 2) ** 2 + math.cos(p(a[0])) * math.cos(p(b[0])) * math.sin(d2 / 2) ** 2))

def load(codes):
    st, lines, links = {s['id']: s for s in base['stations']}, list(base['lines']), list(base['links'])
    for c in codes:
        p = PK[c]
        for s in p['stations']:
            if s['id'] in st: st[s['id']] = dict(st[s['id']], lines=sorted(set(st[s['id']]['lines']) | set(s['lines'])))
            else: st[s['id']] = s
        lines += p['lines']; links += p['links']
    links = [k for k in links if k[0] in st and k[1] in st]
    return st, lines, links

def comps(st, lines, links):
    adj = {i: set() for i in st}
    for l in lines:
        ids = [i for i in l['st'] if i in st]
        for a, b in zip(ids, ids[1:]): adj[a].add(b); adj[b].add(a)
        if l.get('loop') and len(ids) > 2: adj[ids[0]].add(ids[-1]); adj[ids[-1]].add(ids[0])
    for a, b, *_ in links: adj[a].add(b); adj[b].add(a)
    seen, out = set(), []
    for s in st:
        if s in seen: continue
        c, todo = set(), [s]
        while todo:
            x = todo.pop()
            if x in c: continue
            c.add(x); todo += adj[x] - c
        seen |= c; out.append(c)
    return sorted(out, key=len, reverse=True)

def show(c, st, n=8):
    ls = sorted({l for i in c for l in st[i]['lines']})
    return f"{len(c)} stations, lines {', '.join(ls[:6])}{'…' if len(ls) > 6 else ''}: " + ', '.join(f"{st[i]['en']} {st[i]['zh']}" for i in sorted(c)[:n])

problems = 0
def report(title, items):
    global problems
    if items:
        problems += len(items); print(f'\n## {title}'); [print('  - ' + x) for x in items]

# 1. built-in
st, ln, lk = load([])
cs = comps(st, ln, lk); main = next(c for c in cs if 'GZ:体育西路' in c)
report('Built-in only: not reachable from Guangzhou', [show(c, st) for c in cs if c is not main])

# 2. each city alone, and 3. city + trains
NO_RAIL_OK = set()
for c in IDX['cities']:
    st, ln, lk = load([c]); cs = comps(st, ln, lk)
    mine = [x for x in cs if any(st[i].get('city') == c for i in x)]
    big = max(mine, key=lambda x: sum(st[i].get('city') == c for i in x))
    report(f"{IDX['cities'][c]['en']} ({c}) on its own: parts not connected to the rest of the city",
           [show(x, st) for x in mine if x is not big and not all(i.startswith('R:') for i in x)])
    st, ln, lk = load([c, 'CNR']); cs = comps(st, ln, lk); main = next(x for x in cs if 'GZ:体育西路' in x)
    cut = [i for i in st if st[i].get('city') == c and i not in main]
    if cut and len(cut) == sum(st[i].get('city') == c for i in st): NO_RAIL_OK.add(c)
    report(f"{IDX['cities'][c]['en']} ({c}) + trains: city stations not reachable from Guangzhou",
           [f"{len(cut)} of {sum(st[i].get('city') == c for i in st)} stations, e.g. " + ', '.join(st[i]['en'] for i in cut[:6])] if cut else [])

# 3b. trains only
st, ln, lk = load(['CNR']); cs = comps(st, ln, lk); main = next(c for c in cs if 'GZ:体育西路' in c)
report('Trains only: railway stations not reachable from Guangzhou',
       [show(c, st) for c in cs if c is not main and any(i.startswith('R:') for i in c)])

# 4. everything
st, ln, lk = load(list(PK)); cs = comps(st, ln, lk); main = next(c for c in cs if 'GZ:体育西路' in c)
report('Everything downloaded: not reachable from Guangzhou', [show(c, st) for c in cs if c is not main])

# 5. line geometry
far, rep = [], []
for l in ln:
    ids = l['st']
    if len(set(ids)) != len(ids) and not l.get('loop'): rep.append(f"{l['id']} repeats a stop")
    lim = 60 if l.get('kind') == 'rail' or l.get('mode') else 8 if l['id'][:2] not in ('R:',) else 60
    for a, b in zip(ids, ids[1:]):
        if a in st and b in st and st[a].get('ll') and st[b].get('ll'):
            d = hav(st[a]['ll'], st[b]['ll'])
            if l.get('kind') != 'rail' and not l.get('mode') and l.get('kind') != 'bus' and d > lim:
                far.append(f"{l['id']} {l.get('name','')}: {st[a]['en']} {st[a]['zh']} → {st[b]['en']} {st[b]['zh']} {d:.1f} km")
report('Neighbouring stops more than 8 km apart (check positions)', far)
report('Lines with a repeated stop', rep)
print(f'\n{problems} findings')
