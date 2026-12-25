"""Train times and routes of the national services (rail_cn.py). Prints ok, or what is wrong.   python3 source/tools/test_rail_times.py"""
import json, os, sys
T = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, T)
import rail_cn as RC
bad = []
def ok(c, what):
    if not c: bad.append(what)
# the clock: agrees with the published times between any two stops, by distance where there are none
LL = {'a': (30, 110), 'b': (30, 111), 'c': (30, 113), 'd': (30, 114)}
at = RC.clock(['a', 'b', 'c', 'd'], LL, 200, {('a', 'c'): (30, 90), ('a', 'd'): (30, 150)})
ok(at[0] == 0 and abs(at[2] - 90) <= 2 and abs(at[3] - 150) <= 2, 'published times are kept: %s' % at)
ok(25 <= at[1] <= 35, 'a stop in between: about a third of the way: %s' % at)
e = RC.clock(['a', 'b', 'c', 'd'], LL, 200, {('b', 'a'): (9, 25), ('b', 'c'): (9, 70)})
ok(abs(e[1] - 25) <= 2 and abs(e[2] - 95) <= 3 and 25 <= e[3] - e[2] <= 50, 'times from the other direction and from a later stop count too; after the last one, by speed: %s' % e)
# reading all pages again (rail_times.py --again): what changed is listed, and a part of the pages can never replace the whole
import rail_times as RT
O = {'a-b': [40, 50, 60, 90, 100], 'a-c': [30, 50, 60, 90, 100], 'a-d': [12, 50, 60, 90, 100], 'a-e': [2, 50, 60, 90, 100], 'a-f': [20, 50, 60, 90, 100]}
N = {'a-b': [38, 50, 62, 90, 104], 'a-c': [30, 40, 45, 90, 100], 'a-e': [1, 50, 60, 90, 100], 'a-f': [8, 50, 60, 90, 130], 'a-g': [11, 20, 30, 40, 50], 'a-h': [3, 20, 30, 40, 50]}
C = RT.changes(O, N); has = lambda z: [x for x in C if x.startswith(z + ':')]
ok(not has('a-b') and not has('a-e'), 'small differences are not news: %s' % C)
ok(has('a-c') and '60' in has('a-c')[0] and '45' in has('a-c')[0], 'another time: %s' % C)
ok(has('a-d') and 'no train' in has('a-d')[0], 'no train any more: %s' % C)
ok(has('a-f') and '20' in has('a-f')[0] and '130' in has('a-f')[0], 'far fewer trains, another fare: %s' % C)
ok(has('a-g') and not has('a-h'), 'a new direct train is news from 10 a day: %s' % C)
ok(RT.whole(O, O) and not RT.whole({str(i): 0 for i in range(100)}, {str(i): 0 for i in range(94)}) and RT.whole({str(i): 0 for i in range(100)}, {str(i): 0 for i in range(96)}), 'less than 95 % of the pairs is only a part')
ok(len(RT.pages()) > 500 and all(len(x) == 3 for x in RT.pages()), 'the list of pages to read')
# every railway in the app against every published time between two of its stops
import region_lines as RL
D = json.load(open(os.path.join(T, '..', 'data_region.json'))); ST = {s['id']: s for s in D['stations']}; LN = {l['id']: l for l in D['lines']}
J = json.load(open(os.path.join(T, '..', 'rail_times.json')))['pairs']; n = seen = m = 0; own = {x[0] for x in RC.SERVICES}
for l in D['lines']:
    if l['kind'] != 'rail' or l.get('mode'): continue
    sid = l['id']; a = l.get('at'); st = [i[2:] for i in l['st']]
    if sid in own and not a: bad.append(f'{sid}: no published time at all'); continue
    if a and len(a) != len(st): bad.append(f'{sid}: the clock has {len(a)} times for {len(st)} stops'); continue
    P = [ST[i]['ll'] for i in l['st']]; top = 330 if 'G' in l['trains'] else 230 if 'D' in l['trains'] or 'C' in l['trains'] else 130
    if not a:
        a = [0]
        for i in range(1, len(st)): a.append(a[-1] + RC.km(P[i - 1], P[i]) * 1.15 / l['speed'] * 60 + 1.5)
    got = 0
    for i in range(len(st)):
        for j in range(i + 1, len(st)):
            for z in (f'{st[i]}-{st[j]}', f'{st[j]}-{st[i]}'):
                q = J.get(z)
                w = RC.TIMES.get(sid, {}).get(tuple(z.split('-')))
                if w: q = [30, w, w, w]
                elif not q or {(sid, *z.split('-')), (sid, *z.split('-')[::-1])} & RC.OTHERWAY: continue
                got += 1
                if q[0] < 4: continue      # too few trains to say what is usual
                t = a[j] - a[i]; n += 1
                ok(q[1] * .9 - 5 <= t <= q[3] * 1.05 + 5 and abs(t - q[2]) <= max(12, q[2] * .18), f'{sid}: {z} {t:.0f} minutes, the trains take {q[1]} to {q[3]}, usually {q[2]} ({q[0]} trains)')
    y = l.get('yu')     # tickets: the price between any two stops, against the published 2nd class fare
    ok(y or not RC.pairs(sid, st, True) or not set(l['trains']) & set('GDC'), f'{sid}: no fares')
    if y:
        ok(len(y) == len(st) and all(q > p for p, q in zip(y, y[1:])), f'{sid}: the fares do not go up stop by stop: {y}')
        for (p, q), (c, f) in RC.pairs(sid, st, True).items():
            if c < 8: continue
            v = abs(y[st.index(p)] - y[st.index(q)]); m += 1; ok(abs(v - f) <= max(14, f * .2), f'{sid}: {p}-{q} costs {v}, a ticket is {f} ({c} trains)')
    seen += bool(got)
    if sid not in own: continue
    ok(got, f'{sid}: no published time at all')
    for i in range(1, len(st)):
        k = RC.km(P[i - 1], P[i]); v = k * 1.08 / max(a[i] - a[i - 1], .1) * 60
        ok(a[i] > a[i - 1] and v <= top and (v >= 45 or k < 25 or sid == 'QIONGZHOU'), f'{sid}: {st[i-1]} to {st[i]} in {a[i]-a[i-1]} minutes would be {v:.0f} km/h')
    # a stop far off the way between its neighbours: the train doesn't go there (Enshi to Chongqing by Wanzhou North)
    for i in range(1, len(st) - 1):
        d = RC.km(P[i - 1], P[i]) + RC.km(P[i], P[i + 1]); w = RC.km(P[i - 1], P[i + 1])
        ok(d < w * 1.75 + 25 or (sid, st[i]) in RC.BEND, f'{sid}: {st[i]} is a long way round between {st[i-1]} and {st[i+1]}: {d:.0f} km, straight {w:.0f}')
print(f'{n} published times and {m} fares checked on {seen} railways')
# a step that needs a car says how long once: in the step itself, not again (and differently) in the note
for a, b, m, kind, note in RL.LINKS:
    ok(kind != 'taxi' or 'minutes' not in note, f'{a} to {b}: the note gives a second time: {note}')
print('\n'.join(bad) or 'ok'); sys.exit(1 if bad else 0)
