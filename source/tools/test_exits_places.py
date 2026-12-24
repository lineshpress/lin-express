"""Tests for the exits (osm_exits.py) and places (wd_places.py) helpers.
  python3 source/tools/test_exits_places.py      (prints ok)"""
import os, re, sys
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
# a place that a station is named after belongs to that station, also when another one is nearer (Chongqing University: the nearer one is across the
# river); when the station is far away the place is another campus or branch, and it is left out: the station itself is found under that name
UNI = {'id': 'XA:远大', 'zh': '远大', 'll': off(X['ll'], 900, 0)}; ACR = {'id': 'XA:对岸', 'zh': '对岸', 'll': off(X['ll'], 100, 0)}
UEX = {'XA:远大': [['C', 'north', '', '', *off(X['ll'], 880, 0)]], 'XA:对岸': [['A', 'north', '', '', *off(X['ll'], 90, 0)]]}
assert pick_places([item('Yuan University', '远大', 0, 0, kind='university')], [ACR, UNI], UEX, [], 5)[0][2:] == ['XA:远大', 'university', 'C', None, 900]
assert pick_places([item('Yuan University', '远大', -900, 0, kind='university')], [ACR, UNI], UEX, [], 5)[0][2:] == ['XA:远大', 'university', None, None, None]
assert pick_places([item('Yuan University', '远大', -9000, 0, kind='university')], [dict(ACR, ll=off(X['ll'], -9000, 100)), UNI], UEX, [], 5) == []
# hand-written places in the downloadable cities get the exit and the walk from a matching Wikidata place
from wd_places import enrich
cur = [('Giant Wild Goose Pagoda', '大雁塔', 'XA:大雁塔', 'big goose'), ('Bell Tower', '钟楼', 'XA:大雁塔', '', 'B'), ('Nowhere', '无处', 'XA:大雁塔', '')]
got = enrich([item('Big Wild Goose Pagoda', '大雁塔', 600, 0), item('Bell Tower of Xian', '钟楼', -150, 0), item('Far', '无处', 2000, 0)], {X['id']: X}, EX, cur)
# [exit, metres, Wikidata's English name when it differs (an extra search word)]
assert got == {'Giant Wild Goose Pagoda|XA:大雁塔': ['A', 600, 'big wild goose pagoda'], 'Bell Tower|XA:大雁塔': ['B', 150, 'bell tower of xian']}, got
# ---------- final review fixes ----------
import json, tempfile, subprocess
from wd_places import same_place
def at(base, en, zh, links=10, kind='sight', **kw):
    d = item(en, zh, 100, 0, links, kind, base); d.update(kw); return d
# 1. a hand-written place is the same place as a Wikidata one with the city name, brackets or punctuation added — in its own city only
assert same_place(('Saint Sophia Cathedral in Harbin', '哈尔滨圣索菲亚大教堂'), ('Saint Sophia Cathedral', '圣索菲亚教堂'), ('Harbin', '哈尔滨'))
assert same_place(("Bell Tower of Xi'an", '西安钟楼'), ('Bell Tower', '钟楼'), ("Xi'an", '西安'))
assert same_place(('Forbidden City', '故宫'), ('Forbidden City (Palace Museum)', '故宫博物院'), ('Beijing', '北京'))
assert same_place(('Nanchan Temple', '南禪寺'), ('Nanchan Si', '南禅寺'), ('Wuxi', '无锡'))
assert same_place(('Workers Stadium', '工人体育场'), ("Workers' Stadium", '北京工人体育场'), ('Beijing', '北京'))
assert not same_place(('Bund Art Museum', '外滩美术馆'), ('The Bund', '外滩'), ('Shanghai', '上海'))
assert not same_place(('Zhongshan Park', '中山公园'), ("People's Park", '人民公园'), ('Shanghai', '上海'))
NJS = {'id': 'NJ:夫子庙', 'zh': '夫子庙', 'll': [32.02, 118.79]}
curd = [('Forbidden City (Palace Museum)', '故宫博物院', 'NJ:夫子庙', ''), ('Confucius Temple (Fuzimiao)', '夫子庙', 'NJ:夫子庙', ''),
        ("People's Park", '人民公园', 'CD:人民公园', '')]
got = pick_places([at(NJS, 'Forbidden City', '故宫'), at(NJS, 'Nanjing Fuzimiao', '南京夫子庙'), at(NJS, "People's Park", '人民公园')],
                  [NJS], {}, curd, 10, city=('Nanjing', '南京'))
assert [p[0] for p in got] == ["People's Park"], got
# 2. not places a traveller can go to: closed or dissolved, rides inside a park, parts of another place, old cities, wiki categories,
#    former hospitals and universities (a hospital with one Wikipedia article is still a hospital)
bad = [at(X, 'Category:Xianmen (Nanjing)', '仙门'), at(X, 'Former Puji Hospital', '普济医院', kind='hospital'),
       at(X, 'German Hospital', '德国医院旧址', kind='hospital'), at(X, 'Yenching University', '燕京大学', kind='university', gone=True),
       at(X, 'Soarin', '翱翔', ride=True, parents=['Q9']), at(X, 'Khanbaliq', '元大都', settle=True, gone=True),
       at(X, 'Palace of Heavenly Purity', '乾清宫', parents=['Q1']), at(X, "Chang'an", '长安', settle=True, kind='historic site'),
       dict(at(X, 'Zhongnanhai', '中南海', links=200), qid='Q197889')]
good = [dict(at(X, 'Forbidden City', '故宫', links=100, parents=['Q2']), qid='Q1'), dict(at(X, 'Imperial Palaces', '明清皇宫', links=20), qid='Q2'),
        at(X, 'Former Residence of Lu Xun', '鲁迅故居', kind='museum'), at(X, 'Old Summer Palace', '圆明园', gone=True, kind='historic site'),
        at(X, 'Olympic Green', '奥林匹克公园', settle=True, kind='park'), at(X, 'Tianjin Eye', '天津之眼', ride=True),
        at(X, 'Wuxi People\'s Hospital', '无锡市人民医院', links=1, kind='hospital'), at(X, 'Beihai Park', '北海公园', parents=['Q197889']),
        at(X, 'Plaque Museum', '匾额博物馆', links=2, parents=['Q3']), dict(at(X, 'Folk Museum', '民俗博物馆', links=2), qid='Q3')]
got = pick_places(bad + good, [X], {}, [], 20)
assert sorted(p[0] for p in got) == sorted(p['en'] for p in good), got
# 3. Chinese names in simplified characters
assert pick_places([at(X, 'Jinsha Site Museum', '金沙遺址博物館')], [X], {}, [], 5)[0][1] == '金沙遗址博物馆'
# 4. a weak or far Wikidata match gives a hand-written place only the extra search word, not a walk or an exit
cur2 = [('Wuyi Square', '五一广场', 'XA:大雁塔', ''), ('Wenshu Monastery', '文殊院', 'XA:大雁塔', '')]
got = enrich([item('Wuyi Square and Taiping Street', '五一广场', 1300, 0, links=1), item('Wenshu Monastery', '文殊院', 900, 0, links=8)], {X['id']: X}, EX, cur2)
assert got == {'Wuyi Square|XA:大雁塔': [None, None, 'wuyi square and taiping street']}, got
# 5. the monthly check carries on when the exits or places download fails
import update_check as UC
calls = []
def boom(*a): calls.append(a); raise subprocess.CalledProcessError(1, a)
UC.run, run0 = boom, UC.run
assert UC.fetch_exits_places() is False and len(calls) == 2, calls
UC.run = run0
# 7. a city without downloaded places keeps its places; exits are not remade without the street names
import wd_places as WP, osm_exits as OE
tmp = tempfile.mkdtemp(); c0, o0 = WP.CACHE, WP.OUT
WP.CACHE, WP.OUT = tmp, os.path.join(tmp, 'places_auto.json')
json.dump({'places': [['Old Place', '旧地', 'XA:钟楼', 'sight', None, None, 300]], 'enrich': {'Bell Tower|XA:钟楼': ['A', 100, '']}}, open(WP.OUT, 'w'))
out, counts, more = WP.compute()
assert ['Old Place', '旧地', 'XA:钟楼', 'sight', None, None, 300] in out and more.get('Bell Tower|XA:钟楼') == ['A', 100, ''], (out[:3], more)
WP.CACHE, WP.OUT = c0, o0
s0 = OE.STREETS; OE.STREETS = os.path.join(tmp, 'none.json')
try: OE.compute(); assert False, 'remade exits without street names'
except FileNotFoundError: pass
OE.STREETS = s0
# ---------- deferred minors ----------
# entrances named only by their letter ('B1', '2', '1A'), and 號
for (ref, name), want in {('', 'B1'): 'B1', ('', '2'): '2', ('', '1A'): '1A', ('3號口', ''): '3', ('', 'Exit C'): 'C', ('', '大雁塔'): None,
                          ('', 'A口'): 'A', ('', 'Exit'): None}.items():
    assert exit_letter(ref, name) == want, ((ref, name), exit_letter(ref, name), want)
# pinyin apostrophe where a syllable starting with a, o or e would run into the one before
assert street_pinyin('东长安街') == "Dongchang'an Jie", street_pinyin('东长安街')
assert street_pinyin('西安路') == "Xi'an Lu" and street_pinyin('南京东路') == 'Nanjing Donglu'
# names: notes naming the city, China or a number are dropped; PLA abbreviations spelled out; churches and mosques
from wd_places import display_name
assert display_name('Zhongshan Park (Beijing, China)', '北京中山公园', ('Beijing', '北京')) == ('Zhongshan Park', '北京中山公园')
assert display_name('Ciyun Temple (Chongqing)', '慈云寺', ('Chongqing', '重庆')) == ('Ciyun Temple', '慈云寺')
assert display_name('Happy Valley Chengdu', '欢乐谷（成都）', ('Chengdu', '成都')) == ('Happy Valley Chengdu', '欢乐谷')
assert display_name('Chinese destroyer Nanjing', '南京号导弹驱逐舰 (131)', ('Shanghai', '上海')) == ('Chinese destroyer Nanjing', '南京号导弹驱逐舰')
assert display_name("Temple of the Eight Immortals (Ba Xian An)", '八仙宫', ("Xi'an", '西安'))[0] == 'Temple of the Eight Immortals (Ba Xian An)'
assert display_name('PLAJLSF 904th Hospital', '第九〇四医院', ('Wuxi', '无锡'))[0] == 'PLA 904th Hospital'
assert display_name('PLAGF Medical Center', '陆军医院', ('Chongqing', '重庆'))[0] == 'PLA Army Medical Center'
got = pick_places([at(X, 'Zhongshan Park (Xi\'an, China)', '中山公园', kind='park'), at(X, 'St. Mary Church', '圣母堂', kind='temple'),
                   at(X, 'Old Mosque', '清真寺', kind='temple'), at(X, 'Wolong Temple', '卧龙寺', kind='temple')], [X], {}, [], 10, city=("Xi'an", '西安'))
assert sorted((p[0], p[3]) for p in got) == [('Old Mosque', 'mosque'), ('St. Mary Church', 'church'), ('Wolong Temple', 'temple'), ('Zhongshan Park', 'park')], got
# a ride inside an amusement park Wikidata doesn't link it to is left out; a ride on its own (a big wheel) stays
got = pick_places([at(X, 'Crystal Grotto', '晶彩奇航', ride=True), dict(at(X, 'Disneyland', '迪士尼乐园', kind='amusement park'), qid='Q7'),
                   dict(item('Tianjin Eye', '天津之眼', 1300, 0), ride=True)], [X], {}, [], 10)
assert sorted(p[0] for p in got) == ['Disneyland', 'Tianjin Eye'], got
# a generic Wikidata name ("Square") is not added to a hand-written place's search words
got = enrich([item('Square', '天一广场', 100, 0)], {X['id']: X}, EX, [('Tianyi Square', '天一广场', 'XA:大雁塔', '')])
assert got.get('Tianyi Square|XA:大雁塔', [None, None, ''])[2] == '', got
# a place right next to another city's station is never attached to that station
tmp2 = tempfile.mkdtemp(); c0, o0 = WP.CACHE, WP.OUT
WP.CACHE, WP.OUT = tmp2, os.path.join(tmp2, 'places_auto.json')
D = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data_region.json')))
hq = next(s for s in D['stations'] if s['id'] == 'SH:花桥')        # Shanghai Line 11's last stop, in Kunshan next to Suzhou
json.dump([{'qid': 'Q1', 'en': 'Huaqiao Plaza', 'zh': '花桥广场', 'lat': hq['ll'][0], 'lon': hq['ll'][1], 'links': 9, 'kind': 'square'}],
          open(os.path.join(tmp2, 'wd_places_SUZ.json'), 'w'))
out, counts, more = WP.compute()
assert all(p[2].startswith('SUZ:') for p in out if p[0] == 'Huaqiao Plaza'), [p for p in out if p[0] == 'Huaqiao Plaza']
WP.CACHE, WP.OUT = c0, o0
# the monthly report counts places whose exit or walk would change, not only added and removed ones
import osm_exits as OE2
cur = json.load(open(WP.OUT)); one = list(cur['places'][0]); moved = [one[:4] + ['Z9', None, 999]] + [list(p) for p in cur['places'][1:]]
cx, cp = OE2.compute, WP.compute
cs = OE2.step_flags; flags = json.load(open(OE2.STEP))
OE2.compute = lambda: json.load(open(OE2.OUT)); WP.compute = lambda: (moved, {}, cur['enrich']); OE2.step_flags = lambda: flags
r = UC.exits_places()
# ... and stations where only a step-free mark would change
sid = next(iter(flags)); OE2.step_flags = lambda: {**flags, sid: {k: 1 - v for k, v in flags[sid].items()}}
r2 = UC.exits_places()
OE2.compute, WP.compute, OE2.step_flags = cx, cp, cs
assert r == (0, 0, 0, 1), r
assert r2 == (1, 0, 0, 1), r2
# the built exit lists never show the placeholder word 'exit' (an entrance with no side or street shows its letter alone)
DR = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data_region.json')))
assert not [k for k, v in DR['exits'].items() for e in v if e[1] == 'exit'], 'exit text "exit"'
# step-free flags: wheelchair / elevator tags on the entrance itself
from osm_exits import step_flag
for (wh, lift), want in {('yes', ''): 1, ('designated', ''): 1, ('limited', ''): None, ('', 'only'): 1, ('', 'yes'): 1, ('no', 'yes'): 1,
                         ('no', ''): 0, ('', ''): None, ('unknown', 'no'): None}.items():
    assert step_flag(wh, lift) == want, ((wh, lift), step_flag(wh, lift), want)
# an old entrance download (4 columns) still reads, with no flags
e0 = OE.ENT; tf = os.path.join(tempfile.mkdtemp(), 'ent.tsv')
open(tf, 'w').write('?e\t?ref\t?name\t?wkt\n<x>\t"A"\t""\t"POINT(113.3 23.1)"^^<wkt>\n')
OE.ENT = tf; r = OE.read_entrances(); OE.ENT = e0
assert len(r) == 1 and r[0]['step'] is None, r
OE.ENT = tf; h = OE.has_flags(); OE.ENT = e0      # ... and is never used to rewrite the flags: they would all be lost
assert not h
open(tf, 'w').write('?e\t?ref\t?name\t?wkt\t?wh\t?lift\n<x>\t"A"\t""\t"POINT(113.3 23.1)"^^<wkt>\t"yes"\t\n')
OE.ENT = tf; r = OE.read_entrances(); h = OE.has_flags(); OE.ENT = e0
assert r[0]['step'] == 1 and h, r
# several entrances with one letter: step-free when any of them is; "steps" only when all of them are
stx = [{'id': 'GZ:x', 'zh': 'x', 'll': (23.1, 113.3)}]
a2 = assign([{'ref': 'A', 'name': '', 'lat': 23.1003, 'lon': 113.3, 'step': 0}, {'ref': 'A', 'name': '', 'lat': 23.1001, 'lon': 113.3, 'step': 1}], stx)
assert a2['GZ:x'][0]['step'] == 1, a2
two = lambda near, far: assign([{'ref': 'A', 'name': '', 'lat': 23.1001, 'lon': 113.3, 'step': near}, {'ref': 'A', 'name': '', 'lat': 23.1003, 'lon': 113.3, 'step': far}], stx)['GZ:x']
for (n, f), want in {(0, 1): 1, (None, 1): 1, (0, 0): 0, (0, None): None, (None, 0): None}.items():
    got = two(n, f); assert len(got) == 1 and got[0]['lat'] == 23.1001 and got[0]['step'] == want, (n, f, got)
# a street tram stop never takes a metro entrance unless the entrance is named for it
stt = [{'id': 'HK:tram', 'zh': '北街', 'll': (22.2800, 114.1300), 'tram': True}, {'id': 'HK:mtr', 'zh': '堅尼地城', 'll': (22.2815, 114.1300)}]
a3 = assign([{'ref': 'A', 'name': '', 'lat': 22.2801, 'lon': 114.1300}, {'ref': 'B', 'name': '', 'lat': 22.2802, 'lon': 114.1300}], stt)
assert 'HK:tram' not in a3 and len(a3.get('HK:mtr', [])) == 2, a3
a4 = assign([{'ref': 'A', 'name': '北街站A出入口', 'lat': 22.2801, 'lon': 114.1300}], stt)
assert 'HK:tram' not in a4, a4   # a metro station is near: even a named entrance is probably the metro's
a5 = assign([{'ref': 'A', 'name': '北街站A出入口', 'lat': 22.2801, 'lon': 114.1300}], stt[:1])
assert 'HK:tram' in a5, a5
# flags reach the built exits as a third field, only 0 or 1, in built-in and downloadable cities
fl = [(k, e) for k, v in DR['exits'].items() for e in v if len(e) > 2]
assert len(fl) >= 300 and all(e[2] in (0, 1) and len(e) == 3 for k, e in fl), len(fl)
assert any(k.startswith('HK:') for k, e in fl) and any(k.startswith('XA:') for k, e in fl), 'HK and XA flags'
LK = {l['id']: l.get('kind') for l in DR['lines']}
tramx = [k for k in DR['exits'] if k.startswith('HK:') and next(s for s in DR['stations'] if s['id'] == k)['lines'] and
         all(LK.get(l) == 'tram' for l in next(s for s in DR['stations'] if s['id'] == k)['lines'])]
assert not tramx, ('HK tram / light rail stops with exit lists', tramx)
assert 'GZ:地铁香雪站' not in DR['exits'] and any(len(e) > 2 for e in DR['exits']['HK:中環']), 'tram stops lose metro exits; metro stations keep their flags'
# exit texts are plain text: no leftovers of web pages
assert not [(k, e) for k, v in DR['exits'].items() for e in v if re.search(r'&\w+;|\u00a0|<', e[1])], 'web page leftovers in exit texts'
# Xiangxue (Line 6) is where OpenStreetMap and its entrances have it, next to the tram stop of the same name
xx = {s['id']: s['ll'] for s in DR['stations']}
assert OE.metres(xx['GZ:香雪'], (23.175043, 113.495949)) < 60, xx['GZ:香雪']
print('ok')
