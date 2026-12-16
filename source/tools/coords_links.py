"""Fetch coordinates of every page linked from the given articles (one API call per article).
Writes/updates coords_links.json: {article: {linked_title: [lat, lon]}}"""
import sys,json,os,time,urllib.request,urllib.parse
B=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','')
F=B+'coords_links.json'
db=json.load(open(F)) if os.path.exists(F) else {}
UA={'User-Agent':'metro-data-script/1.0 (offline transit guide)'}
def call(params):
    u='https://en.wikipedia.org/w/api.php?'+urllib.parse.urlencode(params)
    for a in range(6):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=40))
        except Exception as e:
            print('retry',e,flush=True); time.sleep(15+a*20)
    raise SystemExit('failed')
for art in sys.argv[1:]:
    if art in db: continue
    out={}; cont={}
    while True:
        d=call(dict(action='query',format='json',generator='links',titles=art,gpllimit='max',gplnamespace=0,prop='coordinates',colimit='max',redirects=1,**cont))
        for p in d.get('query',{}).get('pages',{}).values():
            if 'coordinates' in p: out[p['title']]=[p['coordinates'][0]['lat'],p['coordinates'][0]['lon']]
        if 'continue' in d: cont=d['continue']; time.sleep(2)
        else: break
    db[art]=out; json.dump(db,open(F,'w'),ensure_ascii=False,indent=0)
    print(art,len(out),flush=True); time.sleep(3)
