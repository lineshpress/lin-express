import re,json,sys,os
B=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','')
def parse_hk():
    t=open(B+'hk/List_of_MTR_stations.wiki').read()
    out={}
    for sec in re.split(r'\n==(?!=)',t)[1:]:
        title=sec.split('==')[0].strip()
        rows=[]
        for r in re.split(r'\n\|-',sec):
            m=re.search(r'\|\|\s*\[\[([^\]|]+)\|?([^\]]*)\]\]\s*<br\s*/?>\s*\{\{lang\|zh-hk\|([^}]+)\}\}',r)
            if m: rows.append(dict(en=(m.group(2) or m.group(1)).strip(),zh=m.group(3).strip(),art=m.group(1)))
        if rows: out[title]=rows
    return out
if __name__=='__main__':
    for k,v in parse_hk().items(): print(k,len(v),' | '.join(x['zh']+'/'+x['en'] for x in v))
