"""Row parser that keeps article titles: returns [dict(en, zh, art)] per table, in order."""
import re
def rows(path, start=None, end=None):
    t=open(path).read()
    out=[]
    for r in re.split(r'\n\|-',t):
        m=None
        for line in r.split('\n'):
            m=re.match(r"^\|\|?\s*(?:style=[^|]*\|)?\s*'*\s*(?:\[\[([^\]|]+)\|?([^\]]*)\]\]|\{\{stl\|[^|}]+\|([^}|]+)(?:\|([^}]*))?\}\})",line)
            if m: break
        if not m: continue
        if m.group(1):
            art=m.group(1).strip(); en=(m.group(2) or art).strip()
            if not re.search(r'station|Station',art): continue
        else:
            en=(m.group(4) or m.group(3)).strip(); art=None; en=m.group(3).strip()
        z=re.search(r'\{\{lang\|zh[^|]*\|([^}]+)\}\}',r)
        zh=re.sub(r'[（(].*?[)）]','',z.group(1)).strip() if z else ''
        en=re.sub(r'\s*\{\{small.*','',en).strip()
        out.append(dict(en=en,zh=zh,art=art))
    # de-duplicate consecutive repeats (tables listing a station twice)
    res=[]
    for x in out:
        if x['zh'] and (not res or res[-1]['zh']!=x['zh']): res.append(x)
    zs=[x['zh'] for x in res]
    if start: res=res[zs.index(start):]
    zs=[x['zh'] for x in res]
    if end: res=res[:zs.index(end)+1]
    return res
if __name__=='__main__':
    import sys
    for p in sys.argv[1:]:
        r=rows(p);print('==',p,len(r));print(' | '.join(f"{x['zh']}/{x['en']}" for x in r))
