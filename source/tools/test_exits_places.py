"""Tests for the exits (osm_exits.py) and places (wd_places.py) helpers.
  python3 source/tools/test_exits_places.py      (prints ok)"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from osm_exits import exit_letter, side, street_pinyin, assign

# exit letters from OSM ref / name, in the formats seen in China
for (ref, name), want in {('A', ''): 'A', ('a1', ''): 'A1', ('Exit B', ''): 'B', ('1号口', ''): '1', ('B出入口', ''): 'B',
                          ('', '咸宁路-C口'): 'C', ('', '万胜围站 A出入口'): 'A', ('', '安贞门站西南口'): None,
                          ('', '柳洲东路#1'): '1', ('Gate No. 3', ''): '3', ('', ''): None, ('C口', ''): 'C'}.items():
    got = exit_letter(ref, name)
    assert got == want, ((ref, name), got, want)

# side of the station
assert side((34.26, 108.94), (34.262, 108.942)) == 'north-east', side((34.26, 108.94), (34.262, 108.942))
assert side((34.26, 108.94), (34.258, 108.94)) == 'south'
assert side((34.26, 108.94), (34.26, 108.94)) == ''

# street names in pinyin, written the way Chinese street signs spell them
for zh, want in {'南大街': 'Nan Dajie', '南京东路': 'Nanjing Donglu', '东直门外大街': 'Dongzhimenwai Dajie',
                 '解放路': 'Jiefang Lu', '人民广场': 'Renmin Guangchang'}.items():
    assert street_pinyin(zh) == want, (zh, street_pinyin(zh))

for zh, want in {'汉中路': 'Hanzhong Lu', '东直门南大街': 'Dongzhimen Nandajie', '北大街': 'Bei Dajie', '雁塔西步行街': 'Yantaxi Buxingjie',
                 '中山南路': 'Zhongshan Nanlu'}.items():
    assert street_pinyin(zh) == want, (zh, street_pinyin(zh))
# road names that are passages or side roads
from osm_exits import clean_street
for zh, want in {'北大街辅路': '北大街', '钟楼地下通道': None, '6号线钟楼站过街通道': None, '解放路': '解放路', '某某小区停车场': None}.items():
    assert clean_street(zh) == want, (zh, clean_street(zh))

# entrances to stations
def off(ll, dn, de):          # move dn metres north, de metres east
    import math
    return (ll[0] + dn / 111000, ll[1] + de / (111000 * math.cos(math.radians(ll[0]))))
S = {'id': 'XA:钟楼', 'zh': '钟楼', 'll': [34.26, 108.94]}
T = {'id': 'XA:五路口', 'zh': '五路口', 'll': list(off(S['ll'], 0, 500))}
E = [dict(ref='D10', name='', **dict(zip(('lat', 'lon'), off(S['ll'], 100, -100)))),
     dict(ref='C2', name='', **dict(zip(('lat', 'lon'), off(S['ll'], -100, 100)))),
     dict(ref='A', name='', **dict(zip(('lat', 'lon'), off(S['ll'], 150, 0)))),
     dict(ref='B', name='', **dict(zip(('lat', 'lon'), off(S['ll'], -150, 0)))),    # other hall of the interchange
     dict(ref='A', name='', **dict(zip(('lat', 'lon'), off(S['ll'], 300, 0)))),     # same letter, farther: dropped
     dict(ref='Z', name='', **dict(zip(('lat', 'lon'), off(S['ll'], 2000, 0)))),    # near no station
     dict(ref='', name='五路口-F口', **dict(zip(('lat', 'lon'), off(S['ll'], 0, 200))))]   # nearer S, named for T
a = assign(E, [S, T])
assert [e['letter'] for e in a['XA:钟楼']] == ['A', 'B', 'C2', 'D10'], a['XA:钟楼']
assert abs(a['XA:钟楼'][0]['lat'] - off(S['ll'], 150, 0)[0]) < 1e-9, 'kept the farther A'
assert [e['letter'] for e in a.get('XA:五路口', [])] == ['F'], a.get('XA:五路口')
assert not any(e['letter'] == 'Z' for v in a.values() for e in v)

# ---------- places (wd_places.py) ----------
from wd_places import pick_places
X = {'id': 'XA:大雁塔', 'zh': '大雁塔', 'll': [34.22, 108.96]}
Y = {'id': 'XA:小寨', 'zh': '小寨', 'll': list(off(X['ll'], 3000, 0))}
def item(en, zh, dn, de, links=10, kind='sight', base=X): 
    la, lo = off(base['ll'], dn, de); return {'qid': 'Q' + str(abs(hash(en)) % 99999), 'en': en, 'zh': zh, 'lat': la, 'lon': lo, 'links': links, 'kind': kind}
EX = {'XA:大雁塔': [['A', 'north', '', '', *off(X['ll'], 580, 0)], ['B', 'south', '', '', *off(X['ll'], -200, 0)]]}
P = pick_places([item('Giant Wild Goose Pagoda', '大雁塔', 600, 0, 40)], [X, Y], EX, [], 10)
assert P == [['Giant Wild Goose Pagoda', '大雁塔', 'XA:大雁塔', 'sight', 'A', None, 600]], P
assert pick_places([item('Far Temple', '远寺', 1600, 0)], [X], {}, [], 10) == [], 'over 1.5 km kept'
assert pick_places([item('Q123', '某地', 100, 0), item('大雁塔', '大雁塔', 100, 0), item('', '无名', 100, 0)], [X], {}, [], 10) == []
assert pick_places([item('Big Goose Pagoda', '大雁塔', 100, 0), item('Shaanxi History Museum', '陕西历史博物馆', 100, 0)], [X], {},
                   [('Shaanxi history museum', '陕历博', 'XA:小寨', ''), ('Wild Goose', '大雁塔', 'XA:大雁塔', '')], 10) == [], \
       'duplicates of hand-written places (same English, any case, or same Chinese) are left out'
two = pick_places([item('Pagoda A', '同名', 100, 0, 5), item('Pagoda B', '同名', 120, 0, 9)], [X], {}, [], 10)
assert [p[0] for p in two] == ['Pagoda B'], two
assert pick_places([item('Near X', '近', 100, 0)], [X], {}, [], 10)[0][4] is None
top = pick_places([item('One', '一', 100, 0, 3), item('Two', '二', 100, 0, 7), item('Three', '三', 100, 0, 5)], [X], {}, [], 2)
assert [p[0] for p in top] == ['Two', 'Three'], top
assert 'museum' in pick_places([item('Some Museum', '某博物馆', 100, 0, kind='museum')], [X], {}, [], 5)[0][3]
assert pick_places([item('Long Walk', '远处', 1230, 0)], [X], {}, [], 5)[0][6] == 1200
# hand-written places in the downloadable cities get the exit and the walk from a matching Wikidata place
from wd_places import enrich
cur = [('Giant Wild Goose Pagoda', '大雁塔', 'XA:大雁塔', 'big goose'), ('Bell Tower', '钟楼', 'XA:大雁塔', '', 'B'), ('Nowhere', '无处', 'XA:大雁塔', '')]
got = enrich([item('Big Wild Goose Pagoda', '大雁塔', 600, 0), item('Bell Tower of Xian', '钟楼', -150, 0), item('Far', '无处', 2000, 0)], {X['id']: X}, EX, cur)
# [exit, metres, Wikidata's English name when it differs (an extra search word)]
assert got == {'Giant Wild Goose Pagoda|XA:大雁塔': ['A', 600, 'big wild goose pagoda'], 'Bell Tower|XA:大雁塔': ['B', 150, 'bell tower of xian']}, got
print('ok')
