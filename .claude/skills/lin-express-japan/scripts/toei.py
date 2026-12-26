#!/usr/bin/env python3
"""Toei open data (CC BY 4.0, no key): what stops where, station codes, service alerts.

  python3 toei.py stations Asakusa                          codes, English and Japanese names, position
  python3 toei.py stops Asakusa Sengakuji Kuramae Weekday   which train types stop there, how often, how long
  python3 toei.py alerts                                    service alerts now, with the size of the download

Lines: Asakusa Mita Shinjuku Oedo Arakawa NipporiToneri. Days: Weekday SaturdayHoliday.
Station names in ids have no hyphens (HigashiGinza). Credit wherever this is shown: Bureau of Transportation, Tokyo Metropolitan Government (Toei), CC BY 4.0.
"""
import collections, json, sys, urllib.parse, urllib.request

API = 'https://api-public.odpt.org/api/v4/odpt:'

def get(kind, **q):
    q = {'odpt:operator': 'odpt.Operator:Toei', **{'odpt:' + k: v for k, v in q.items()}}
    url = API + kind + '?' + urllib.parse.urlencode(q)
    raw = urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'transit-guide/1.0'}), timeout=60).read()
    return json.loads(raw), len(raw)

last = lambda s: s.split('.')[-1]
mins = lambda t: ((int(t[:2]) + 24 if int(t[:2]) < 4 else int(t[:2])) * 60) + int(t[3:])

def stations(line):
    rows, _ = get('Station', railway=f'odpt.Railway:Toei.{line}')
    for s in sorted(rows, key=lambda s: s['odpt:stationCode']):
        print(s['odpt:stationCode'], last(s['owl:sameAs']), '|', s['odpt:stationTitle']['en'], s['dc:title'], s['geo:lat'], s['geo:long'])

def stops(line, a, b, day='Weekday'):
    trains, _ = get('TrainTimetable', railway=f'odpt.Railway:Toei.{line}', calendar=f'odpt.Calendar:{day}')
    if not trains: sys.exit('No timetable for that line and day.')
    runs = []
    for t in trains:
        at = {}
        for x in t['odpt:trainTimetableObject']:
            at[last(x.get('odpt:departureStation') or x['odpt:arrivalStation'])] = x.get('odpt:departureTime') or x.get('odpt:arrivalTime')
        runs.append((t, at, list(at)))
    for s in (a, b):
        if not any(s in at for _, at, _ in runs): sys.exit(f'No train calls at "{s}": check the spelling with "stations {line}".')
    hit = lambda at, order: a in at and b in at and order.index(b) > order.index(a)
    way = {t['odpt:railDirection'] for t, at, o in runs if hit(at, o)}
    kinds = collections.defaultdict(lambda: [0, collections.Counter(), set(), collections.Counter()])
    for t, at, order in runs:
        if a not in at or order[-1] == a or t['odpt:railDirection'] not in way: continue
        k = kinds[last(t['odpt:trainType'])]
        to = last((t.get('odpt:destinationStation') or ['?'])[0])
        if hit(at, order): k[0] += 1; k[2].add(mins(at[b]) - mins(at[a])); k[3][to] += 1
        else: k[1][f'to {to}, last call on this line {order[-1]}'] += 1
    print(f'{line} line, {day}, {a} to {b} (that direction only)')
    for name, (yes, no, m, dest) in kinds.items():
        if yes: print(f'  {name}: {yes} stop there, {min(m)}-{max(m)} min, toward {", ".join(d for d, _ in dest.most_common(8))}')
        if no: print(f'  {name}: {sum(no.values())} DO NOT: ' + '; '.join(f'{n} {w}' for w, n in no.most_common(6)))

def alerts():
    rows, size = get('TrainInformation')
    print(size, 'bytes')
    for r in rows:
        print(last(r['odpt:railway']), r['dc:date'], (r.get('odpt:trainInformationStatus') or {}).get('ja', 'normal'), '|', r['odpt:trainInformationText']['ja'])

if __name__ == '__main__':
    f = {'stations': stations, 'stops': stops, 'alerts': alerts}.get(sys.argv[1] if len(sys.argv) > 1 else '')
    if not f: sys.exit(__doc__)
    try: f(*sys.argv[2:])
    except TypeError: sys.exit(__doc__)
