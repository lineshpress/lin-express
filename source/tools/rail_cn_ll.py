"""Positions for the national railway stations in rail_cn.py, from OpenStreetMap.

  OSM_KEEP=railway_station,station,halt python3 source/tools/osm_extract.py CN_RAIL 73 18 135 54
  python3 source/tools/rail_cn_ll.py
  -> source/coords_rail_cn.json  {zh: [lat, lon]}   (committed, so the build needs no download)

A station is found by its OSM name (北京西站). Where a name is used more than once, the place nearest
the city's centre wins (metro cities) or the matches must agree within 3 km; anything else is reported.
Data © OpenStreetMap contributors, ODbL.
"""
import json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rail_cn as RC
from osm_city import CENTRE

# names used by more than one station (Tai'an in Shandong and in Taiwan): roughly where the right one is
HINT = {'庐山': (29.62, 115.93), '赣州': (25.83, 114.97), '阜新': (42.03, 121.66), '辽宁朝阳': (41.5, 120.4), '峨眉': (29.57, 103.45), '南靖': (24.6, 117.4), '泰安': (36.17, 117.03), '沧州西': (38.31, 116.76), '万州北': (30.83, 108.4), '文昌': (19.6, 110.7), '山南': (29.25, 91.76),
        '海口': (20.03, 110.16), '东方': (19.09, 108.69), '三亚': (18.3, 109.49), '拉萨': (29.63, 91.07), '林芝': (29.53, 94.44)}
SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')


def hav(a, b):
    t = math.pi / 180; dl = (b[0] - a[0]) * t; dn = (b[1] - a[1]) * t
    h = math.sin(dl / 2) ** 2 + math.cos(a[0] * t) * math.cos(b[0] * t) * math.sin(dn / 2) ** 2
    return 2 * 6371 * math.asin(math.sqrt(h))


def main():
    osm = json.load(open(os.path.join(SRC, '.cache', 'osm_CN_RAIL.json')))
    by = {}
    for o in osm:
        by.setdefault((o['name'] or '').split(' ')[0], []).append(o)   # '哈密 قۇمۇل' -> 哈密
    out = json.load(open(os.path.join(SRC, 'coords_rail_cn.json'))) if os.path.exists(os.path.join(SRC, 'coords_rail_cn.json')) else {}
    miss, odd = [], []
    for zh, en, city, big in RC.STATIONS:
        hits = by.get(zh, []) + by.get(zh + '站', []) or by.get(zh + '火车站', [])
        if not hits:
            if zh not in out: miss.append(zh)
            continue
        hits.sort(key=lambda o: o['class'] != 'railway_station')
        near = HINT.get(zh) or CENTRE.get(city)
        if near:
            best = min(hits, key=lambda o: hav((o['lat'], o['lon']), near))
            if hav((best['lat'], best['lon']), near) > 80: odd.append(f'{zh}: {hav((best["lat"], best["lon"]), near):.0f} km from {city}')
        else:
            best = hits[0]
            far = [o for o in hits if hav((o['lat'], o['lon']), (best['lat'], best['lon'])) > 3]
            if far: odd.append(f'{zh}: {len(hits)} places named {zh}站, up to {max(hav((o["lat"], o["lon"]), (best["lat"], best["lon"])) for o in far):.0f} km apart')
        out[zh] = [round(best['lat'], 5), round(best['lon'], 5)]
    json.dump(dict(sorted(out.items())), open(os.path.join(SRC, 'coords_rail_cn.json'), 'w'), ensure_ascii=False, indent=0)
    print(f'{len(out)} placed; missing: {" ".join(miss) or "none"}')
    for x in odd: print('check', x)


if __name__ == '__main__':
    main()
