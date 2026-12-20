"""Fetch the Wikidata answers for many cities at once, so add_city.py can run from the saved answers.

  python3 source/tools/wd_prefetch.py [CODE …]     (default: every city in cities/catalog.json not yet fetched)
  then:  python3 source/tools/add_city.py CODE --cached

Both query services limit how often one address may ask (and this cloud's address is shared), so asking
once for a group of cities is far quicker than two queries per city. Writes source/.cache/wd_CODE_lines.json
and wd_CODE_stations.json, the same files city_wikidata.py makes.
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.argv, _args = sys.argv[:1], sys.argv[1:]
import city_wikidata as W

SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); CACHE = os.path.join(SRC, '.cache')
GROUP = 6          # systems per stations query (keeps each query well inside the 60 s limit)


def many(template, qids):
    q = template.format(s='SYSX', zh=W.ZH.format('zh')).replace('wd:SYSX', '?sys')
    q = q.replace('SELECT ', 'SELECT ?sys ', 1).replace('WHERE {', 'WHERE { VALUES ?sys { ' + ' '.join('wd:' + x for x in qids) + ' }', 1)
    return W.sparql(q)


def main():
    cat = json.load(open(os.path.join(SRC, 'cities', 'catalog.json')))
    codes = _args or [c for c in cat if not os.path.exists(os.path.join(CACHE, f'wd_{c}_stations.json'))]
    codes = [c for c in codes if cat.get(c, {}).get('qid')]
    by = {cat[c]['qid']: c for c in codes}
    print('cities:', ' '.join(codes), flush=True)
    for kind, tmpl, size in (('lines', W.LINE_Q, 40), ('stations', W.ST_Q, GROUP)):
        todo = [c for c in codes if not os.path.exists(os.path.join(CACHE, f'wd_{c}_{kind}.json'))]
        for i in range(0, len(todo), size):
            part = todo[i:i + size]
            rows = many(tmpl, [cat[c]['qid'] for c in part])
            for c in part:
                mine = [r for r in rows if r['sys']['value'].rsplit('/', 1)[-1] == cat[c]['qid']]
                json.dump(mine, open(os.path.join(CACHE, f'wd_{c}_{kind}.json'), 'w'))
            print(f'{kind}: ' + ', '.join(f'{c} {sum(1 for r in rows if r["sys"]["value"].endswith("/" + cat[c]["qid"]))}' for c in part), flush=True)


if __name__ == '__main__':
    main()
