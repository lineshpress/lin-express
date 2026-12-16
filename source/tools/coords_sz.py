import json, urllib.request, urllib.parse, time, os, re
import os; B=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','')
L=json.load(open(B+'lines_raw.json'))
import sys
CF=B+'coords_cache_sz.json'
cache=json.load(open(B+'coords_cache.json'))
sysname={'GZ':'Guangzhou Metro','SZ':'Shenzhen Metro'}
def ok(v): return v and 22.4<v[0]<23.95 and 112.8<v[1]<114.8
def get(title):
    for hop in range(3):
        url="https://en.wikipedia.org/w/index.php?"+urllib.parse.urlencode({"title":title,"action":"raw"})
        for a in range(4):
            time.sleep(1.2+a*20)
            try:
                txt=urllib.request.urlopen(urllib.request.Request(url,headers={"User-Agent":"metro-data-script/1.0 (offline transit guide)"}),timeout=30).read().decode(); break
            except Exception as e:
                if '404' in str(e): return None
                print('retry',title,e,flush=True); txt=None
        if txt is None: return None
        m=re.match(r"#REDIRECT\s*\[\[([^\]#]+)",txt,re.I)
        if m: title=m.group(1); continue
        return txt
def parse_coord(txt):
    for m in re.finditer(r"\{\{\s*[Cc]oord\s*\|([^}]*)\}\}", txt):
        parts=[p.strip() for p in m.group(1).split('|') if '=' not in p]
        try:
            if len(parts)>=4 and parts[1] in 'NS' and parts[3] in 'EW' or (len(parts)>=4 and parts[1] in ('N','S')):
                return [float(parts[0])*(1 if parts[1]=='N' else -1), float(parts[2])*(1 if parts[3]=='E' else -1)]
            # DMS: d m s N d m s E  or d m N d m E
            idx=[i for i,p in enumerate(parts) if p in ('N','S','E','W')]
            if len(idx)>=2:
                a=parts[:idx[0]]; b=parts[idx[0]+1:idx[1]]
                f=lambda xs: sum(float(x)/60**i for i,x in enumerate(xs))
                return [f(a)*(1 if parts[idx[0]]=='N' else -1), f(b)*(1 if parts[idx[1]]=='E' else -1)]
            return [float(parts[0]), float(parts[1])]
        except Exception: continue
    m=re.search(r"\|\s*latitude\s*=\s*([\d.]+).*?\|\s*longitude\s*=\s*([\d.]+)", txt, re.S)
    if m: return [float(m.group(1)), float(m.group(2))]
    return None
seen=set()
for l in L:
    if l['city']!='SZ': continue
    for s in l['stations']:
        n=s['en']; key=(l['city'],n)
        if key in seen: continue
        seen.add(key)
        opts=[f"{n} station ({sysname[l['city']]})", f"{n} station", f"{n} railway station", f"{n} station ({'Guangzhou' if l['city']=='GZ' else 'Shenzhen'})", f"{n} station (Foshan Metro)"]
        if any(ok(cache.get(o)) for o in opts): continue
        for o in opts:
            if o in cache and cache[o] is None and not o.endswith('Metro)'): continue
            txt=get(o)
            c=parse_coord(txt) if txt else None
            cache[o]=[c[0],c[1],o] if c else None
            if ok(c): break
        json.dump(cache,open(CF,'w'))
        print(l['city'],n,'->',[o for o in opts if ok(cache.get(o))][:1],flush=True)
