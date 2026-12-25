import sys, json, re
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import parse
import os; B=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','')
def segs(f):
    r,d=parse.rows_with_dist(B+f)
    return r,d
def flat(f, t=0, s=None):
    r,d=segs(f)
    if s is None: out=[x for seg in r[t] for x in seg]
    else: out=list(r[t][s])
    return out
def sl(lst, a=None, b=None, drop=()):
    zs=[x['zh'] for x in lst]
    i=zs.index(a) if a else 0
    j=zs.index(b) if b else len(lst)-1
    out=lst[i:j+1] if i<=j else list(reversed(lst[j:i+1]))
    return [x for x in out if x['zh'] not in drop]
gz='gz/Line_%s_(Guangzhou_Metro).wiki'; szf='sz/Line_%s_(Shenzhen_Metro).wiki'
L=[]
def add(city, id, name, color, stations, **kw):
    st=[dict(en=x['en'].strip(), zh=x['zh'].strip()) for x in stations]
    L.append(dict(city=city,id=id,name=name,color='#'+color.lower(),stations=st,**kw))
# ---------------- Guangzhou ----------------
add('GZ','GZ1','Line 1','f3d03e',flat(gz%1))
add('GZ','GZ2','Line 2','00629b',flat(gz%2,0,0))
r3=segs(gz%3)[0][0]     # 机场南 (Airport South): closed since 7 May 2026 with Terminal 1 (line_status.json)
add('GZ','GZ3','Line 3','eca154',r3[0]+r3[1], note='If a train shows a nearer terminus than the one named here, it still works as long as that terminus is past your stop.')
add('GZ','GZ3N','Line 3 (North branch)','eca154',[r3[0][-1]]+r3[2], drop=['机场南'], note='Line 3 runs as two separate services: the main line (Haibang ↔ Tianhe Coach Terminal) and this north branch (Tiyu Xilu ↔ Airport North). To go between them, change trains at Tiyu Xilu (体育西路).')
add('GZ','GZ4','Line 4','00843d',flat(gz%4), drop=['官桥'])
add('GZ','GZ5','Line 5','c5003e',flat(gz%5))
add('GZ','GZ6','Line 6','80225f',flat(gz%6))
add('GZ','GZ7','Line 7','97d700',flat(gz%7), drop=['洪圣沙'])
add('GZ','GZ8','Line 8','008c95',flat(gz%8,0,0))
add('GZ','GZ9','Line 9','71cc98',flat(gz%9))
add('GZ','GZ10','Line 10','7389b2',flat(gz%10,0,0))
add('GZ','GZ11','Line 11','ffb40c',flat(gz%11), drop=['广州火车站'], loop=True)
r12=flat(gz%12)
# Line 12's middle section and Line 13's west section open at 12:00 on 30 Dec 2026 (Guangzhou Metro, reported 18 Dec 2026).
# The app uses whichever lines apply when it starts ('open'/'shut', Beijing time). Remove the shut ones after the date.
GZ1230='2026-12-30T12:00:00+08:00'
add('GZ','GZ12W','Line 12 (West)','505d12',sl(r12,'浔峰岗','广州体育馆'),shut=GZ1230)
add('GZ','GZ12E','Line 12 (East)','505d12',sl(r12,'二沙岛','大学城南'),shut=GZ1230)
add('GZ','GZ12','Line 12','505d12',r12,open=GZ1230)
add('GZ','GZ13S','Line 13','8e8c13',flat(gz%13,0,1),shut=GZ1230)
add('GZ','GZ13','Line 13','8e8c13',flat(gz%13,0,0)+flat(gz%13,0,1),open=GZ1230)
r14=segs(gz%14)[0][0]
main14=[x for x in r14[0] if x['zh']!='广州火车站']
add('GZ','GZ14','Line 14','81312f',main14, note='Express trains skip some stations – if your stop is small, take a train marked 普通 / Local.')
add('GZ','GZ14B','Line 14 (Knowledge City branch)','81312f',[x for x in main14 if x['zh']=='新和']+r14[1])
add('GZ','GZ18','Line 18','0047ba',sl(flat(gz%18,0,0),'冼村','万顷沙'), note='Express trains skip Longtan and Shaxi.')
add('GZ','GZ21','Line 21','201747',flat(gz%21), note='Rapid express trains only stop at Tangdong, Huangcun, Tianhe Smart City, Shenzhoulu, Suyuan, Shuixi, Zhenlong, Fenggang, Zengcheng Square.')
add('GZ','GZ22','Line 22','cd5228',sl(flat(gz%22),'芳村','番禺广场'))
add('GZ','GZAPM','APM Line','00b5e2',flat('gz/Zhujiang_New_Town_Automated_People_Mover_System.wiki'))
add('GZ','GZGF','Guangfo Line','c4d600',flat('gz/Guangfo_line.wiki'))
# ---------------- Shenzhen ----------------
add('SZ','SZ1','Line 1','00ab39',flat(szf%1))
l2=flat(szf%2); l8=flat(szf%8)
for x in l8:
    if x['en']=='Liantang': x['zh']='莲塘'
add('SZ','SZ2','Line 2 / Line 8','db6d1c',l2+l8[1:], note='Lines 2 and 8 run as one through service (Chiwan ↔ Xichong). Some trains terminate at Liantang (莲塘) or Xiaomeisha (小梅沙).')
add('SZ','SZ3','Line 3','00a2e1',flat(szf%3))
add('SZ','SZ4','Line 4','dc241f',flat(szf%4))
add('SZ','SZ5','Line 5','9950b2',flat(szf%5))
add('SZ','SZ6','Line 6','3abca8',flat(szf%6))
add('SZ','SZ6B','Line 6 Branch','037776',flat('sz/Line_6_Branch_(Shenzhen_Metro).wiki'))
add('SZ','SZ7','Line 7','0035ad',flat(szf%7))
add('SZ','SZ9','Line 9','846e74',flat(szf%9))
add('SZ','SZ10','Line 10','f8779e',flat(szf%10,0,1))
add('SZ','SZ11','Line 11','6a1d44',flat(szf%11), note='Express trains skip some stations; business-class carriages cost extra.')
add('SZ','SZ12','Line 12','a192b2',flat(szf%12))
add('SZ','SZ13','Line 13','de7c00',sl(flat(szf%13),'深圳湾口岸','李松蓢',drop=('西丽高铁站',)))
add('SZ','SZ14','Line 14','f2c75c',sl(flat(szf%14),'岗厦北','沙田'), note='Express trains skip some stations.')
add('SZ','SZ16','Line 16','1e22aa',flat(szf%16))
add('SZ','SZ20','Line 20','88dbdf',flat(szf%20,0,0))
for l in L:
    drop=l.pop('drop',[])
    l['stations']=[s for s in l['stations'] if s['zh'] not in drop]
    for s in l['stations']:
        s['zh']=re.sub(r"[（(].*?[)）]","",s['zh']).strip()
        assert s['zh'], (l['id'], s)
    zs=[s['zh'] for s in l['stations']]
    assert len(set(zs))==len(zs), (l['id'], zs)
    print(l['id'], len(zs), zs[0], '↔', zs[-1])
json.dump(L, open(B+'lines_raw.json','w'), ensure_ascii=False, indent=0)
