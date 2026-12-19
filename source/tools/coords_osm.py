"""Fill station positions that Wikipedia lacks from OpenStreetMap data, via the
Overture Maps base/infrastructure 'transit' extract (public S3 bucket).

  python3 tools/coords_osm.py EXTRACT.json   -> writes coords_osm.json {id: [lat, lon]}

EXTRACT.json is a list of {class, name, lat, lon} rows pulled from
s3://overturemaps-us-west-2/release/<date>/theme=base/type=infrastructure/ with
subtype 'transit' inside the region's bounding box (see the docstring of q3 in
the session notes; pyarrow + row-group bbox statistics, ~1 minute).
Only stations whose position is still estimated (est) are looked up; a match must be
within 12 km of the estimate (estimates come from interpolation along the line).
For PREFER regions every station is looked up and the OSM position wins (build_region.py)."""
import json, sys, math, re, collections
B = __file__.rsplit('/tools/', 1)[0] + '/'
def hav(a, b):
    p1, p2 = math.radians(a[0]), math.radians(b[0]); dp = p2 - p1; dl = math.radians(b[1] - a[1])
    return 2 * 6371 * math.asin(math.sqrt(math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2))
def norm(n): return re.sub(r'(地铁站|火车站|站)$', '', re.sub(r'[\s（(].*$', '', n or ''))
rows = json.load(open(sys.argv[1]))
RANK = {'subway_station': 0, 'railway_station': 0, 'halt': 1, 'station': 1, 'platform': 2, 'stop_position': 3, 'tram_stop': 3}
by = collections.defaultdict(list)
for r in rows:
    if r.get('name'): by[norm(r['name'])].append(r)
data = json.load(open(B + 'data_region.json'))
out = json.load(open(B + 'coords_osm.json')) if len(sys.argv) > 2 else {}
miss = []
PREFER = ('WH:',)   # regions where OpenStreetMap beats Wikipedia (Wuhan articles often carry copied coordinates)
for s in data['stations']:
    if not s.get('est') and not s['id'].startswith(PREFER): continue
    keys = {norm(s['zh'])}
    if s['id'].startswith('R:'): keys.add(norm(s['zh']))
    cands = [r for k in keys for r in by.get(k, [])]
    cands = [r for r in cands if hav((r['lat'], r['lon']), s['ll']) < (40 if s['id'].startswith('R:') else 20 if s['id'].startswith(PREFER) else 12)]
    if not cands: miss.append(s['id']); continue
    best = min(RANK.get(r['class'], 4) for r in cands)
    cs = [r for r in cands if RANK.get(r['class'], 4) == best]
    near = min(cs, key=lambda r: hav((r['lat'], r['lon']), s['ll']))
    grp = [r for r in cs if hav((r['lat'], r['lon']), (near['lat'], near['lon'])) < 0.6]
    out[s['id']] = [round(sum(r['lat'] for r in grp) / len(grp), 6), round(sum(r['lon'] for r in grp) / len(grp), 6)]
json.dump(out, open(B + 'coords_osm.json', 'w'), ensure_ascii=False, indent=0, sort_keys=True)
print(len(out), 'positions;', len(miss), 'still missing:', ' '.join(miss))
