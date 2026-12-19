"""Fetch (or refresh) one city's metro, ready to become a region pack.

  python3 source/tools/add_city.py CODE [--cached]

1. Downloads the system from Wikidata (tools/city_wikidata.py; the id comes from
   cities/catalog.json, made by tools/city_catalog.py --lookup).
2. Pulls OpenStreetMap stations for the area the stations cover (tools/osm_extract.py) and
   runs step 1 again from the cached answers, filling positions Wikidata lacks.
3. Prints the report. Then:
   - compare it with the official map; put corrections in pack_meta.CITIES[CODE]['fix']
     (drop / add / rename stations, skip a line, set a tram's kind) so they survive a refresh;
   - add the city's settings to pack_meta.CITIES (province, fares, hours, payment, places in
     tools/places.py);
   - python3 source/tools/build_region.py && python3 source/tools/build.py
"""
import json, os, subprocess, sys
T = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.join(T, '..')
code = sys.argv[1]
cat = json.load(open(os.path.join(SRC, 'cities', 'catalog.json')))
qid = cat[code]['qid']
run = lambda *a: subprocess.run([sys.executable, *a], check=True)
cached = ['--cached'] if '--cached' in sys.argv else []
osm = os.path.join(SRC, '.cache', f'osm_{code}.json')
if not os.path.exists(osm):
    run(os.path.join(T, 'city_wikidata.py'), code, qid, *cached)
    C = json.load(open(os.path.join(SRC, 'cities', code + '.json')))
    ll = [s['ll'] for l in C['lines'] for s in l['st'] if 'll' in s]
    la = sorted(x[0] for x in ll); lo = sorted(x[1] for x in ll)
    # trim the extreme 1 % (a stray coordinate should not blow up the box), then pad 5 km
    k = max(0, len(ll) // 100)
    box = [lo[k] - 0.06, la[k] - 0.05, lo[-1 - k] + 0.06, la[-1 - k] + 0.05]
    run(os.path.join(T, 'osm_extract.py'), code, *map(str, box))
    cached = ['--cached']
run(os.path.join(T, 'city_wikidata.py'), code, qid, '--osm', osm, *cached)
