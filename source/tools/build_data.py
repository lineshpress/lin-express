import json, math
import os; B=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','')
L=json.load(open(B+'lines_raw.json'))
import os
cache=json.load(open(B+'coords_cache.json'))
if os.path.exists(B+'coords_cache_sz.json'):
    for k,v in json.load(open(B+'coords_cache_sz.json')).items():
        if v or k not in cache: cache[k]=v
sysname={'GZ':'Guangzhou Metro','SZ':'Shenzhen Metro'}
box={'GZ':(22.55,23.95,112.95,113.95),'SZ':(22.45,22.95,113.75,114.65)}
def look(city,n):
    opts=[f"{n} station ({sysname[city]})", f"{n} station", f"{n} railway station", f"{n} station (Foshan Metro)", f"{n} station ({'Guangzhou' if city=='GZ' else 'Shenzhen'})"]
    a,b,c,d=box[city]
    for o in opts:
        v=cache.get(o)
        if v and a<v[0]<b and c<v[1]<d: return v[:2]
    return None
# station registry keyed by city+zh
S={}; out_lines=[]
for l in L:
    ids=[]
    for s in l['stations']:
        k=l['city']+':'+s['zh']
        if k not in S:
            S[k]=dict(id=k,city=l['city'],en=s['en'],zh=s['zh'],ll=None,lines=[])
        st=S[k]
        if st['ll'] is None: st['ll']=look(l['city'],s['en'])
        if l['id'] not in st['lines']: st['lines'].append(l['id'])
        ids.append(k)
    out_lines.append(dict(id=l['id'],city=l['city'],name=l['name'],color=l['color'],st=ids,loop=l.get('loop',False),note=l.get('note',''),**{k:l[k] for k in ('open','shut') if l.get(k)}))
# drop duplicate coords
from collections import defaultdict
grp=defaultdict(list)
for k,v in S.items():
    if v['ll']: grp[(round(v['ll'][0],3),round(v['ll'][1],3))].append(k)
for g in grp.values():
    if len(g)>1:
        for k in g: S[k]['ll']=None; S[k]['bad']=1
def hv(a,b):
    t=math.pi/180;dl=(b[0]-a[0])*t;dn=(b[1]-a[1])*t
    h=math.sin(dl/2)**2+math.cos(a[0]*t)*math.cos(b[0]*t)*math.sin(dn/2)**2;return 2*6371*math.asin(math.sqrt(h))
FAST={'GZ18','GZ22','GZ14','GZ21','GZ14B','SZ11','SZ14','GZ4','GZ3N','GZ3','GZ9'}
for it in range(4):
    for l in out_lines:
        st=l['st'];lim=12 if l['id'] in FAST else 6
        for i,k in enumerate(st):
            if not S[k]['ll']: continue
            nb=[]
            for dr in (-1,1):
                j=i+dr
                while 0<=j<len(st) and not S[st[j]]['ll']: j+=dr
                if 0<=j<len(st): nb.append((S[st[j]]['ll'],abs(j-i)))
            nb=[n for n,g in nb if True] if False else nb
            if nb and all(hv(S[k]['ll'],n)>lim*g for n,g in nb):
                print('outlier',l['id'],k); S[k]['ll']=None; S[k]['bad']=1
# interpolate missing coords along lines (repeat passes)
for _ in range(6):
    for l in out_lines:
        st=l['st']
        for i,k in enumerate(st):
            if S[k]['ll']: continue
            # find nearest known neighbours on each side
            lo=next(((j,S[st[j]]['ll']) for j in range(i-1,-1,-1) if S[st[j]]['ll']),None)
            hi=next(((j,S[st[j]]['ll']) for j in range(i+1,len(st)) if S[st[j]]['ll']),None)
            if lo and hi:
                t=(i-lo[0])/(hi[0]-lo[0]); S[k]['ll']=[lo[1][0]+(hi[1][0]-lo[1][0])*t, lo[1][1]+(hi[1][1]-lo[1][1])*t]; S[k]['est']=1
            elif (lo or hi) and _>2:
                ref=lo or hi; dr=-1 if lo else 1
                j=ref[0]+dr
                while 0<=j<len(st) and not S[st[j]]['ll']: j+=dr
                if 0<=j<len(st):
                    p2=S[st[j]]['ll']; g=abs(ref[0]-j); m=abs(i-ref[0])/g
                    S[k]['ll']=[ref[1][0]+(ref[1][0]-p2[0])*m, ref[1][1]+(ref[1][1]-p2[1])*m]
                else: S[k]['ll']=[ref[1][0]+0.01, ref[1][1]]
                S[k]['est']=1
missing=[k for k,v in S.items() if not v['ll']]
est=[k for k,v in S.items() if v.get('est')]
print('stations',len(S),'missing',len(missing),'estimated',len(est))
print('EST:', ' '.join(est))
# loop orientation
for l in out_lines:
    if l['loop']:
        pts=[S[k]['ll'] for k in l['st']]
        a=sum(pts[i][1]*pts[(i+1)%len(pts)][0]-pts[(i+1)%len(pts)][1]*pts[i][0] for i in range(len(pts)))
        l['fwdCCW']= a>0  # x=lon,y=lat: positive area => counterclockwise
        print(l['id'],'forward is', 'anticlockwise (outer)' if a>0 else 'clockwise (inner)')
for v in S.values():
    v['ll']=[round(v['ll'][0],5),round(v['ll'][1],5)] if v['ll'] else None
from pypinyin import lazy_pinyin
AL={'GZ:广州南站':['gz south','guangzhou south railway station','canton south'],'GZ:广州东站':['gz east','guangzhou east railway station'],
'GZ:广州火车站':['guangzhou railway station','guangzhou station','gz station'],'GZ:机场南':['baiyun airport terminal 1','gz airport','canton airport','airport'],
'GZ:机场北':['baiyun airport terminal 2','gz airport','canton airport','airport'],'GZ:广州塔':['canton tower'],'GZ:广州白云站':['baiyun railway station'],
'GZ:庆盛':['nansha north railway station','nanshabei'],'SZ:深圳北站':['sz north','shenzhen north railway station'],
'SZ:罗湖':['shenzhen railway station','shenzhen station','luohu port','luohu border'],'SZ:福田口岸':['futian port','futian border'],
'SZ:福田':['futian railway station'],'SZ:机场':['shenzhen airport','baoan airport','sz airport','airport'],'SZ:机场东':['shenzhen airport','airport'],
'SZ:深圳湾口岸':['shenzhen bay port'],'SZ:莲塘口岸':['liantang port'],'SZ:皇岗口岸':['huanggang port'],'SZ:光明城':['guangmingcheng railway station']}
for v in S.values():
    v['py']=''.join(lazy_pinyin(v['zh']))
    if v['id'] in AL: v['al']=AL[v['id']]
    v.pop('bad',None)
json.dump(dict(stations=list(S.values()),lines=out_lines),open(B+'data.json','w'),ensure_ascii=False,separators=(',',':'))
