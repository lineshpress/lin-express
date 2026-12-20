"""Pull railway / metro stations inside a bounding box from OpenStreetMap, via the Overture Maps
'base/infrastructure' transit extract on its public S3 bucket (no API key; about a minute).

  python3 source/tools/osm_extract.py NAME MIN_LON MIN_LAT MAX_LON MAX_LAT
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
    name = sys.argv[1]; X0, Y0, X1, Y1 = map(float, sys.argv[2:6])
    s3 = pfs.S3FileSystem(anonymous=True, region='us-west-2')
    base = f'overturemaps-us-west-2/release/{latest(s3)}/theme=base/type=infrastructure/'
    files = [f.path for f in s3.get_file_info(pfs.FileSelector(base)) if f.path.endswith('.parquet')]
    out = []; t = time.time()
    for fp in files:
        pf = pq.ParquetFile(fp, filesystem=s3); md = pf.metadata
        ix = {md.schema.column(i).path: i for i in range(md.num_columns)}
        rgs = []
        for r in range(md.num_row_groups):
            g = md.row_group(r); st = lambda n: g.column(ix[n]).statistics
            if st('bbox.xmin').min <= X1 and st('bbox.xmax').max >= X0 and st('bbox.ymin').min <= Y1 and st('bbox.ymax').max >= Y0: rgs.append(r)
        if not rgs: continue
        rows = []
        for r in rgs:   # one row group at a time, filtered before conversion: a country-sized box fits in memory
            tb = pf.read_row_group(r, columns=['subtype', 'class', 'names', 'bbox', 'sources'])
            tb = tb.filter(pc.and_(pc.equal(tb['subtype'], 'transit'), pc.is_in(tb['class'], value_set=pa.array(KEEP))))
            rows += tb.to_pylist(); del tb
        for row in rows:
            bb = row['bbox']
            if row['subtype'] == 'transit' and row['class'] in KEEP and X0 <= bb['xmin'] <= X1 and Y0 <= bb['ymin'] <= Y1:
                n = row['names'] or {}
                rid = next((s['record_id'] for s in row['sources'] or [] if s.get('dataset') == 'OpenStreetMap' and s.get('record_id')), '')
                en = dict(n.get('common') or []).get('en')
                out.append({'class': row['class'], 'name': n.get('primary'), 'lat': round((bb['ymin'] + bb['ymax']) / 2, 6), 'lon': round((bb['xmin'] + bb['xmax']) / 2, 6),
                            'osm': rid.split('@')[0], **({'en': en} if en else {})})
    os.makedirs(os.path.join(SRC, '.cache'), exist_ok=True)
    json.dump(out, open(os.path.join(SRC, '.cache', f'osm_{name}.json'), 'w'), ensure_ascii=False)
    print(f'{len(out)} stops in {time.time() - t:.0f} s -> source/.cache/osm_{name}.json')


if __name__ == '__main__':
    main()
