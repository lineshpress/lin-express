"""Metro, light-rail, monorail, tram and train routes from OpenStreetMap, read straight from the weekly
planet file on AWS's public data registry (s3://osm-pds, no account needed). Only the relation part of
the file is read (the last ~55 of ~4,600 chunks), so this takes a few minutes, not a 130 GB download.

  python3 source/tools/osm_routes.py        -> source/.cache/osm_routes.json   (not committed)

Each route: {id, tags: {name, ref, colour, network, …}, members: [[type n/w/r, id, role], …]} with the
stops in running order. Routes whose name, network or operator has Chinese characters are kept.
city_wikidata.py uses them, with the stop names from osm_extract.py, to check each line's station order.
Each chunk is saved as it is read, so an interrupted run carries on where it stopped.
Data © OpenStreetMap contributors, ODbL. Needs: pip install pyarrow
"""
import json, os, re, sys, time
import pyarrow.fs as pfs, pyarrow.orc as orc, pyarrow.compute as pc

SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
CACHE = os.path.join(SRC, '.cache')
MODES = ['subway', 'light_rail', 'monorail', 'tram', 'train']
CJK = re.compile(r'[\u4e00-\u9fff]')


def latest(s3):
    years = sorted(f.path for f in s3.get_file_info(pfs.FileSelector('osm-pds')) if re.search(r'/20\d\d$', f.path))
    for y in reversed(years):
        orcs = sorted(f.path for f in s3.get_file_info(pfs.FileSelector(y)) if f.path.endswith('.orc'))
        if orcs: return orcs[-1]


def main():
    s3 = pfs.S3FileSystem(anonymous=True, region='us-east-1')
    path = latest(s3); tag = path.rsplit('/', 1)[-1][:-4]
    parts = os.path.join(CACHE, 'osm_routes_' + tag); os.makedirs(parts, exist_ok=True)
    o = orc.ORCFile(s3.open_input_file(path))
    last = lambda i: (lambda c: c[len(c) - 1].as_py())(o.read_stripe(i, columns=['type']).column(0))
    lo, hi = 0, o.nstripes - 1
    while lo < hi:                                         # the file is sorted: nodes, ways, then relations
        m = (lo + hi) // 2
        if last(m) == 'relation': hi = m
        else: lo = m + 1
    print(f'{path}: relations in chunks {lo}–{o.nstripes - 1}', flush=True)
    t = time.time(); out = []
    for i in range(lo, o.nstripes):
        part = os.path.join(parts, f'{i}.json')
        if not os.path.exists(part):
            b = o.read_stripe(i, columns=['id', 'type', 'tags', 'members'])
            route = pc.map_lookup(b.column('tags'), 'route', 'first')
            keep = pc.and_(pc.equal(b.column('type'), 'relation'), pc.is_in(route, value_set=__import__('pyarrow').array(MODES)))
            rows = []
            for r in b.filter(pc.fill_null(keep, False)).to_pylist():
                tg = dict(r['tags'] or [])
                if tg.get('type') == 'route' and CJK.search(tg.get('name', '') + tg.get('network', '') + tg.get('operator', '')):
                    rows.append({'id': r['id'], 'tags': tg, 'members': [[m['type'][0], m['ref'], m['role']] for m in r['members'] or []]})
            json.dump(rows, open(part, 'w'), ensure_ascii=False)
            print(f'  chunk {i}: {len(rows)} routes ({time.time() - t:.0f} s)', flush=True)
        out += json.load(open(part))
    json.dump({'source': path, 'routes': out}, open(os.path.join(CACHE, 'osm_routes.json'), 'w'), ensure_ascii=False)
    print(f'{len(out)} routes -> source/.cache/osm_routes.json')


if __name__ == '__main__':
    main()
