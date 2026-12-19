"""Fill coordinates the article text leaves to Wikidata ({{coord}} with no numbers), using
Wikipedia's GeoData API (prop=coordinates), 50 titles per request. Updates coords_cache_region.json."""
import json, os, sys, time, urllib.request, urllib.parse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import coords_region as CR
UA = {"User-Agent": "metro-data-script/1.0 (offline transit guide)"}
def geo(titles):
    q = urllib.parse.urlencode({'action': 'query', 'prop': 'coordinates', 'redirects': 1, 'format': 'json', 'titles': '|'.join(titles)})
    for a in range(5):
        time.sleep(1.5 + a * 20)
        try:
            d = json.load(urllib.request.urlopen(urllib.request.Request('https://en.wikipedia.org/w/api.php?' + q, headers=UA), timeout=40)); break
        except Exception as e: print('retry', e, flush=True)
    else: return {}
    back = {}
    for x in d['query'].get('normalized', []) + d['query'].get('redirects', []): back.setdefault(x['to'], []).append(x['from'])
    out = {}
    for p in d['query']['pages'].values():
        c = p.get('coordinates')
        if not c: continue
        ll = [c[0]['lat'], c[0]['lon']]
        names = [p['title']]; i = 0
        while i < len(names): names += back.get(names[i], []); i += 1
        for n in names: out[n] = ll
    return out
if __name__ == '__main__':
    todo = []
    for key, opts in CR.candidates():
        if CR.lookup(opts): continue
        todo += [o for o in opts if CR.cache.get(o) is None]
    todo = list(dict.fromkeys(todo)); print('titles', len(todo))
    got = 0
    for i in range(0, len(todo), 50):
        r = geo(todo[i:i + 50])
        for t in todo[i:i + 50]:
            if t in r and CR.ok(r[t]): CR.cache[t] = r[t]; got += 1
        json.dump(CR.cache, open(CR.F, 'w'), ensure_ascii=False)
    left = [k for k, o in CR.candidates() if not CR.lookup(o)]
    print('filled', got, 'still missing', len(left)); print(' '.join(left))
