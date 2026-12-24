"""Tests for exits_zh.py, which reads exit signs out of Chinese Wikipedia articles.
  python3 source/tools/test_exits_zh.py      (prints ok)"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from exits_zh import read, line, same_exit, simp, near, find, items, keep_en, HKROADS
H = '===出入口===\n'
def eq(got, want): assert got == want, '\n got %s\nwant %s' % (got, want)
# Guangzhou / Foshan: one template per exit; a bus stop is not a place to walk to
eq(read(H + '{{GFMTR Exit Table Item |Exit=B |Fac= |Pic=Exit B.jpg |Sign=中山一路 |Dest=杨箕村站（东行①、②号分站） |Desttype=bus }}\n'
        '{{GFMTR Exit Table Item |Exit=E1 |Sign=梅东路 |Dest=福今路、[[梅花村]]、[[南部战区]][[某空军医院|空军医院]] |Bus=某某站（北行） }}\n'
        '{{GFMET-I |Exit=C |Fac=盲升 |Fac2=斜扶 |Sign=[[魁奇二路]] |Dest=文华中路、佛山市中级人民法院 |Bus=湾华站（西行）}}\n==接驳交通==\n{{GFMET-I |Exit=Z |Sign=不是 |Dest=}}'),
   {'B': ('中山一路', []), 'E1': ('梅东路', ['福今路', '梅花村', '南部战区空军医院']), 'C': ('魁奇二路', ['文华中路', '佛山市中级人民法院'])})
# Hong Kong: a table; one sign cell can stand for two exits, and a sign can cover the next column too
eq(read(H + '{| class="wikitable"\n| colspan="4" style="background-color:#{{rail color|港鐵|ISL}};"|\n|-\n! 編號 \n! 指示 \n! 建議前往的目的地<ref>{{cite web|url=https://a|title=圖|x=1}}</ref>\n! 圖片 \n|-\n! colspan=4 | 中央大堂\n|-\n'
        '| {{港鐵出口|A|1|附=車}} \n| rowspan=2 | [[永樂街]] \n| 德輔道中238號、[[德輔道|德輔道中]]、東-{}-協商業大廈 \n| [[File:x.jpg|200px]]\n|-\n| {{港鐵出口|A|2}} \n| 99 Bonham、[[文咸街|文咸東街]]\n| [[File:y.jpg|200px]]\n|-\n'
        '| {{綠底白字出口|D|附=扶}} \n| colspan="2"|[[朗日路]] \n| [[File:z.jpg|200px]] \n|-\n| rowspan="2"| {{港鐵出口|E|附=升}} \n| rowspan="2" | [[元朗站 (輕鐵)|輕鐵]]\n| rowspan="2" |{{rail color box|港鐵|LRT|croute}} [[元朗站 (輕鐵)|元朗站]]<br>{{rail icon|香港輕鐵|610}}\n| [[File:1.jpg|200px]] \n|-\n|[[File:2.jpg|200px]]\n|-\n| {{港鐵出口|附=升}}\n| 電梯\n| 電梯\n|}'),
   {'A1': ('永樂街', ['德輔道中238號', '德輔道中', '東協商業大廈']), 'A2': ('永樂街', ['99 Bonham', '文咸東街']), 'D': ('朗日路', []), 'E': ('輕鐵', ['元朗站'])})
# Shenzhen: the picture can stand before the text, cells can share a line, extra columns for lifts
eq(read(H + '{| class="wikitable"\n! 出口编号 !! 照片 !! 建议前往的目的地\n|-\n| {{港鐵出口|A|附=升}} || [[File:A.jpg|150px]] || 福华路北侧、益田路\n|-\n| {{港鐵出口|C|附=盲}} || || 福华路南侧、[[福田COCO Park|福田星河COCO Park]]、JUSCO购物公园店（已关闭）、城中雅苑\n|}'),
   {'A': ('', ['福华路北侧', '益田路']), 'C': ('', ['福华路南侧', '福田星河COCO Park', '城中雅苑'])})
eq(read(H + '{| class="wikitable"\n! style="width:150px" colspan=2 | 出口编号及设施\n! 主出口图片\n! 垂直电梯图片\n! style="width:300px" | 建议前往的目的地\n|-\n| rowspan="3" align="center" bgcolor={{深圳地铁颜色|11}}|\n|-\n| {{绿底白字出口|A|附=盲斜}}\n| [[File:a.jpg|250px]]\n| align="center" | 不适用\n| 宝安大道西侧（北）、新和村\n|-\n'
        '| {{绿底白字出口|B|附=盲}}<br>坡道位于垂直电梯处 \n| [[File:b.jpg|250px]]\n| [[File:c.jpg|250px]]\n| {{深圳地铁路线标志|4|s}}B出口<hr />宝安大道西侧（南）\n|-\n| colspan="5" bgcolor="#EEEEEE" |{{绿底白字出口|註=盲斜升扶廁}}\n|}'),
   {'A': ('', ['宝安大道西侧（北）', '新和村']), 'B': ('', ['宝安大道西侧（南）'])})
# a template whose parts are places; words that only introduce the list
eq(read(H + '{| class="wikitable"\n! 编号 !! 图片 !! 目的地\n|-\n| {{港鐵出口|A}} ||[[File:Q.jpg|150px]]|| {{spml|听海大道东侧|七号路北侧|sep=x}}、自贸大厦\n|-\n| {{港鐵出口|B}} || || 通往深南大道北侧、白石洲、世界花园等地\n|}'),
   {'A': ('', ['听海大道东侧', '七号路北侧', '自贸大厦']), 'B': ('', ['深南大道北侧', '白石洲', '世界花园'])})
eq(read('没有这一节'), {})
# the app says B where the station now signs B1 and B2, or has B1/B2 in one: both signs, one after the other
R = {'A': ('甲路', ['乙']), 'B1': ('丙路', ['丁']), 'B2': ('戊街', ['丁', '己']), 'C10': ('庚', [])}
eq(find(R, 'A'), ('甲路', ['乙'])); eq(find(R, 'B'), ('丙路、戊街', ['丁', '己'])); eq(find(R, 'B1/B2'), ('丙路、戊街', ['丁', '己'])); eq(find(R, 'B3'), None); eq(find(R, 'D'), None)
# stations share names: the article must be about a station in the same place (Dongping in Foshan is not Dongping in Baiyun, 37 km away)
assert near([22.9676, 113.12369], [23.2538, 113.3126]) is False and near([23.35516, 113.2955], [23.3525, 113.3008]) is True and near([22.5, 114.0], None) is True
# one line for the app: the sign first, nothing twice, cut between places and never inside one
eq(line('永樂街', ['德輔道中', '永樂街', '上環文娛中心']), '永樂街、德輔道中、上環文娛中心')
eq(line('中山一路', []), '中山一路')
eq(line('甲路', ['一二三四五六七八九十', '壹贰叁肆伍陆柒捌玖拾'], 16), '甲路、一二三四五六七八九十')
eq(line('', []), '')
# Guangdong is written in simplified characters, whatever the writer typed; Hong Kong keeps its own
eq(simp('福華路北側、購物公園'), '福华路北侧、购物公园')
# the same letter can have moved to another street since the English list was written: then it is not the same exit
assert same_exit('Zhongshan Yilu', '中山一路、梅花路') is True
assert same_exit('Kuiqi 2nd Road, Foshan Metro Building', '魁奇二路、佛山地铁大厦') is True
assert same_exit('Jiefang Road (N), 1234 Space', '解放路北侧、1234空间') is True
assert same_exit('Gonghe Donglu', '中山一路、梅东路') is False
for en, zh in (('Zhongshan 8th Road', '中山八路、南岸路'), ('Siyou New Road', '寺右新马路'), ('Yuancun 2nd Cross Road', '员村二横路'), ('Airport Road', '机场路、百信广场'), ('Haide 3rd Street (N)', '海德三道北侧'),
               ('Luosui Straight Street', '萝穗直街'), ('Central Ring West Road', '中环西路'), ('Central North Street', '中心北大街'), ('Tairan 7th Road, Huitong Building', '泰然七路'), ('West Side of Xinghai Boulevard (N)', '兴海大道西侧（北）'), ('Dongping 3th Road', '东平三路')):
    assert same_exit(en, zh) is True, (en, zh)
assert same_exit('Central Ring East Road', '中心南大街、尚法街') is False
assert same_exit('Hanggang Road', '赤湾六路北侧') is False
assert same_exit('Tianhe Festival Walk', '天河又一城') is None      # no street to compare: can't tell
assert items('听海大道西侧（暂未启用）、桂湾三路、某广场（在建）') == ['桂湾三路']
assert items('东湖路、海印桥总站、沿江东路站（东行）、公交站：南油地铁站B出口、港航路北侧（西)、THE LOHAS 康城、The LOHAS 康城') == ['东湖路', '海印桥总站', '港航路北侧（西）', 'THE LOHAS 康城']
assert items('何文田邨／愛民邨 ／朗賢峯') == ['何文田邨／愛民邨／朗賢峯']
# Hong Kong's streets don't sound alike in the two languages: pairs of names from the map decide
assert HKROADS['des voeux road central'] == '德輔道中'
assert same_exit('Des Voeux Road Central', '德輔道中', 'HK') is True and same_exit('Nathan Road, Golden Plaza', '彌敦道', 'HK') is True
assert same_exit('Lei Yue Mun Road', '協和街', 'HK') is False      # Kwun Tong: the two lists have C and D the other way round
assert same_exit('Flower Market Road', '旺角警署', 'HK') is None
# the English stays behind the Chinese when it says more than the sign: at Prince Edward B1 and B2 both only say 旺角警署
assert keep_en('Flower Market Road', '旺角警署', []) is True and keep_en('Queensway Plaza', '金鐘廊', []) is True
assert keep_en('Zhongshan Yilu', '中山一路', []) is False and keep_en('south-west', '中山一路', []) is False
assert keep_en('Kuiqi 2nd Road, Foshan Metro Building', '魁奇二路', []) is True and keep_en('Kuiqi 2nd Road, Foshan Metro Building', '魁奇二路', ['佛山地铁大厦']) is False
# the lists in the app: no leftovers of the web page they came from, and the streets two other sources agree on
import json, re
B = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data_base.json')))['exits']
bad = [(k, e) for k, l in B.items() for e in l if re.search(r'\dpx|thumb|---|\||\[\[|\{\{', e[1])]; assert not bad, bad
got = lambda k, l: next(e[1] for e in B[k] if e[0] == l)
for k, l, has, hasnt in (('GZ:文化公园', 'D', "Zhen'an", 'Xidi'), ('GZ:文化公园', 'E', "Liu'ersan", 'Zhen'), ('SZ:机场东', 'D', "Bao'an", 'Hangzhan'), ('GZ:杨箕', 'F', 'Gonghe Lu', 'Donglu'), ('GZ:琶洲', 'E', 'Huizhan East Road', 'Xingang'),
                         ('HK:落馬洲', 'A', 'Ha Wan Tsuen', 'px'), ('HK:杏花邨', 'A2', 'Paradise Mall', 'thumb')):
    assert has in got(k, l) and hasnt not in got(k, l), (k, l, got(k, l))
# and what the Chinese version shows for them
from lang import exit_streets
Z = exit_streets(); assert Z['GZ:杨箕']['A'] == '中山一路', Z['GZ:杨箕']; assert Z['HK:太子']['B1'].startswith('旺角警署 ') and 'Flower Market' in Z['HK:太子']['B1'], Z['HK:太子']
n = sum(len(v) for v in Z.values()); assert n > 1100, n
print('ok')
