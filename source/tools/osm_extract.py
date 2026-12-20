"""Pull railway / metro stations inside a bounding box from OpenStreetMap, via the Overture Maps
'base/infrastructure' transit extract on its public S3 bucket (no API key; about a minute).

  python3 source/tools/osm_extract.py NAME MIN_LON MIN_LAT MAX_LON MAX_LAT
  python3 source/tools/osm_extract.py --boxes boxes.json        many areas in one pass ({NAME: [box]})
  -> source/.cache/osm_NAME.json  [{class, name, en?, lat, lon, osm}, …]   (not committed; osm = 'n123' / 'w456')

Used by city_wikidata.py (--osm) and coords_osm.py to place stations Wikidata/Wikipedia have no
position for. Data © OpenStreetMap contributors, ODbL. Needs: pip install pyarrow
"""
import json, os, sys, time
import pyarrow as pa, pyarrow.compute as pc, pyarrow.fs as pfs, pyarrow.parquet as pq

SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
KEEP = tuple(os.environ['OSM_KEEP'].split(',')) if os.environ.get('OSM_KEEP') else ('subway_station', 'railway_station', 'stop_position', 'platform', 'halt', 'tram_stop', 'station')   # OSM_KEEP=railway_station,station for rail only


def latest(s3):
    rel = [f.path.rsplit('/', 1)[-1] for f in s3.get_file_info(pfs.FileSelector('overturemaps-us-west-2/release/')) if f.type == pfs.FileType.Directory]
    return sorted(rel)[-1]


def main():
    if sys.argv[1] == '--boxes':      # many areas in one pass: a JSON file {NAME: [min_lon, min_lat, max_lon, max_lat]}
        boxes = {k: tuple(v) for k, v in json.load(open(sys.argv[2])).items()}
    else:
        boxes = {sys.argv[1]: tuple(map(float, sys.argv[2:6]))}
    X0, Y0 = min(b[0] for b in boxes.values()), min(b[1] for b in boxes.values())
    X1, Y1 = max(b[2] for b in boxes.values()), max(b[3] for b in boxes.values())
    s3 = pfs.S3FileSystem(anonymous=True, region='us-west-2')
    base = f'overturemaps-us-west-2/release/{latest(s3)}/theme=base/type=infrastructure/'
    files = [f.path for f in s3.get_file_info(pfs.FileSelector(base)) if f.path.endswith('.parquet')]
    out = {k: [] for k in boxes}; t = time.time()
    hit = lambda b, x0, y0, x1, y1: x0 <= b[2] and x1 >= b[0] and y0 <= b[3] and y1 >= b[1]
    for fp in files:
        pf = pq.ParquetFile(fp, filesystem=s3); md = pf.metadata
        ix = {md.schema.column(i).path: i for i in range(md.num_columns)}
        rgs = []
        for r in range(md.num_row_groups):
            g = md.row_group(r); st = lambda n: g.column(ix[n]).statistics
            if any(hit(b, st('bbox.xmin').min, st('bbox.ymin').min, st('bbox.xmax').max, st('bbox.ymax').max) for b in boxes.values()): rgs.append(r)
        for r in rgs:   # one row group at a time, filtered before conversion: a country-sized box fits in memory
            tb = pf.read_row_group(r, columns=['subtype', 'class', 'names', 'bbox', 'sources'])
            tb = tb.filter(pc.and_(pc.equal(tb['subtype'], 'transit'), pc.is_in(tb['class'], value_set=pa.array(KEEP))))
            for row in tb.to_pylist():
                bb = row['bbox']
                into = [k for k, b in boxes.items() if b[0] <= bb['xmin'] <= b[2] and b[1] <= bb['ymin'] <= b[3]]
                if not into: continue
                n = row['names'] or {}
                rid = next((s['record_id'] for s in row['sources'] or [] if s.get('dataset') == 'OpenStreetMap' and s.get('record_id')), '')
                en = dict(n.get('common') or []).get('en')
                rec = {'class': row['class'], 'name': n.get('primary'), 'lat': round((bb['ymin'] + bb['ymax']) / 2, 6), 'lon': round((bb['xmin'] + bb['xmax']) / 2, 6),
                       'osm': rid.split('@')[0], **({'en': en} if en else {})}
                for k in into: out[k].append(rec)
            del tb
    os.makedirs(os.path.join(SRC, '.cache'), exist_ok=True)
    for k, v in out.items():
        json.dump(v, open(os.path.join(SRC, '.cache', f'osm_{k}.json'), 'w'), ensure_ascii=False)
    print(f'{sum(map(len, out.values()))} stops for {len(out)} area(s) in {time.time() - t:.0f} s -> source/.cache/osm_NAME.json', flush=True)


if __name__ == '__main__':
    main()
