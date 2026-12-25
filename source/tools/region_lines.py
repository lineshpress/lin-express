"""Line and rail-service definitions for the Guangdong-wide network (everything beyond the
original Guangzhou + Shenzhen metros, which come from build_lines.py / build_data.py).

Metro, tram and light-rail lines are parsed from Wikipedia articles in fs/, dg/, hk/, mo/, tram/.
Rail services are written by hand from the rail articles in rail/ (station order, open sections),
as the trains actually run (through services), not as infrastructure.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import parse2, parse_hk
B = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '')

def P(path, start=None, end=None, drop=()):
    return [x for x in parse2.rows(B + path, start, end) if x['zh'] not in drop]

HKL = parse_hk.parse_hk()
def hk(line, order=None, start=None, end=None, drop=()):
    rows = HKL[line]
    by = {r['zh']: r for r in rows}
    if order: rows = [by[z] for z in order]
    zs = [r['zh'] for r in rows]
    if start: rows = rows[zs.index(start):]
    zs = [r['zh'] for r in rows]
    if end: rows = rows[:zs.index(end) + 1]
    return [r for r in rows if r['zh'] not in drop]

# (city, id, name, colour, stations, extra)
METRO = []
def add(city, id, name, color, st, **kw):
    METRO.append(dict(city=city, id=id, name=name, color='#' + color.lower(), st=st, **kw))

# ---------- Foshan ----------
add('FS', 'FS2', 'Foshan Line 2', 'f5333f', P('fs/Line_2_(Foshan_Metro).wiki', '南庄', '广州南站'))
add('FS', 'FS3', 'Foshan Line 3', '004db3', P('fs/Line_3_(Foshan_Metro).wiki', '顺德学院站', '佛山大学'))
add('FS', 'FSTNH1', 'Nanhai Tram Line 1', '5eb3e4', P('fs/Nanhai_Tram_Line_1.wiki'), kind='tram')
# ---------- Dongguan ----------
add('DG', 'DG1', 'Dongguan Line 1', '034ea2', P('dg/Line_1_(Dongguan_Rail_Transit).wiki', '东莞西站', '梅塘'))
add('DG', 'DG2', 'Dongguan Line 2', 'ed1c24', P('dg/Line_2_(Dongguan_Rail_Transit).wiki'))
# ---------- Guangzhou trams ----------
add('GZ', 'GZTHZ1', 'Haizhu Tram', '43b02a', P('tram/Haizhu_Tram.wiki', drop=('会展西',)), kind='tram')     # 会展西: closed since 18 May 2025 for a tunnel (line_status.json)
add('GZ', 'GZTHP1', 'Huangpu Tram Line 1', 'bd0000', P('tram/Huangpu_Tram_Line_1.wiki', drop=('开萝大道',)), kind='tram')
for _s in METRO[-1]['st']:     # 1.3 km from the metro station of the same name; the stop next to that one is 地铁水西站
    if _s['zh'] == '水西': _s['zh'], _s['en'] = '水西（有轨电车）', 'Shuixi (tram)'
# ---------- Hong Kong (MTR) ----------
add('HK', 'HKISL', 'Island line', '007dc5', hk('Island line'))
add('HK', 'HKTWL', 'Tsuen Wan line', 'ed1d24', hk('Tsuen Wan line'))
add('HK', 'HKKTL', 'Kwun Tong line', '00ab4e', hk('Kwun Tong line'))
add('HK', 'HKTKL', 'Tseung Kwan O line', '7d499d', hk('Tseung Kwan O line', order=['北角', '鰂魚涌', '油塘', '調景嶺', '將軍澳', '坑口', '寶琳']))
add('HK', 'HKTKLB', 'Tseung Kwan O line (LOHAS Park)', '7d499d', hk('Tseung Kwan O line', order=['北角', '鰂魚涌', '油塘', '調景嶺', '將軍澳', '康城']),
    note='Trains to LOHAS Park (康城) and to Po Lam (寶琳) share the line as far as Tseung Kwan O. Check the 往 sign.')
add('HK', 'HKTCL', 'Tung Chung line', 'f7943e', hk('Tung Chung line', order=['香港', '九龍', '奧運', '南昌', '荔景', '青衣', '欣澳', '東涌']))
add('HK', 'HKAEL', 'Airport Express', '00888a', hk('Airport Express', order=['香港', '九龍', '青衣', '機場', '博覽館']),
    note='Airport Express has its own higher fare. Trains run about every 10–12 minutes.')
add('HK', 'HKDRL', 'Disneyland Resort line', 'f173ac', hk('Disneyland Resort line', order=['欣澳', '迪士尼']))
add('HK', 'HKEAL', 'East Rail line', '53b7e8', hk('East Rail line', end='羅湖', drop=('馬場', '落馬洲')),
    note='Trains go to Lo Wu (羅湖) or Lok Ma Chau (落馬洲): both are border crossings. First Class carriage costs extra.')
add('HK', 'HKEALB', 'East Rail line (Lok Ma Chau)', '53b7e8', hk('East Rail line', drop=('馬場', '羅湖')),
    note='Trains go to Lo Wu (羅湖) or Lok Ma Chau (落馬洲): both are border crossings. First Class carriage costs extra.')
add('HK', 'HKTML', 'Tuen Ma line', '923011', hk('Tuen Ma line'))
add('HK', 'HKSIL', 'South Island line', 'bac429', hk('South Island line', order=['金鐘', '海洋公園', '黃竹坑', '利東', '海怡半島']))
# ---------- Macau (LRT) ----------
add('MO', 'MOTPL', 'Taipa line', '96c93c', P('mo/Taipa_line.wiki'))
add('MO', 'MOSPV', 'Seac Pai Van line', '8966c3', P('mo/Seac_Pai_Van_line.wiki'))
add('MO', 'MOHQL', 'Hengqin line', 'b82a3c', P('mo/Hengqin_line.wiki'))

# ---------- Wuhan ----------
def wh(f, **kw): return P('wh/' + f + '.wiki', **kw)
add('WH', 'WH1', 'Line 1', '0067a1', wh('Line_1_(Wuhan_Metro)'))
add('WH', 'WH2', 'Line 2', 'ec9cbb', wh('Line_2_(Wuhan_Metro)'),
    note='Airport line: Tianhe Airport (天河机场) to Hankou station and across the river to Wuchang and Optics Valley. Some trains turn back before the ends: check the 往 sign.')
add('WH', 'WH3', 'Line 3', 'd3b466', wh('Line_3_(Wuhan_Metro)'))
add('WH', 'WH4', 'Line 4', 'a6d30b', wh('Line_4_(Wuhan_Metro)'),
    note='Links Wuhan station (武汉火车站), Wuchang station and Hanyang. Some trains turn back before the ends: check the 往 sign.')
add('WH', 'WH5', 'Line 5', 'a43034', wh('Line_5_(Wuhan_Metro)'))
add('WH', 'WH6', 'Line 6', '007128', wh('Line_6_(Wuhan_Metro)'))
add('WH', 'WH7', 'Line 7', 'eb7c16', [s for s in wh('Line_7_(Wuhan_Metro)') if s['zh'] != '余彭塆'])   # reserved, never opened
add('WH', 'WH8', 'Line 8', '9dabaa', wh('Line_8_(Wuhan_Metro)'))
add('WH', 'WH11', 'Line 11', 'f6d300', wh('Line_11_(Wuhan_Metro)', start='江安路'))   # Huangjinkou–Jiang'an Road still under construction
add('WH', 'WH12', 'Line 12', '00a3e9', wh('Line_12_(Wuhan_Metro)'), loop=True)
add('WH', 'WH16', 'Line 16', 'c24c6d', wh('Line_16_(Wuhan_Metro)'))
add('WH', 'WH19', 'Line 19', '469c7f', wh('Line_19_(Wuhan_Metro)'))
add('WH', 'WHYL', 'Yangluo Line', 'b2007b', wh('Yangluo_Line'))

SYSTEM = {'WH': 'Wuhan Metro', 'FS': 'Foshan Metro', 'DG': 'Dongguan Rail Transit', 'HK': 'MTR', 'MO': 'Macau LRT', 'GZ': 'Guangzhou'}

# ---------- Rail stations: zh -> (en, city, wikipedia title or None) ----------
R = {}
def rs(zh, en, city, title=None, big=False):
    R[zh] = dict(zh=zh, en=en, city=city, title=title or f'{en} railway station', big=big)
for zh, en, c, t, big in [
    ('广州南', 'Guangzhou South', 'GZ', None, True), ('广州东', 'Guangzhou East', 'GZ', None, True),
    ('广州', 'Guangzhou', 'GZ', None, True), ('广州北', 'Guangzhou North', 'GZ', None, False),
    ('广州白云', 'Guangzhou Baiyun', 'GZ', None, True), ('南沙北', 'Nansha North (Qingsheng)', 'GZ', 'Nansha North railway station', False),
    ('番禺', 'Panyu', 'GZ', None, False), ('广州新塘', 'Guangzhou Xintang', 'GZ', None, False), ('增城', 'Zengcheng', 'GZ', None, False),
    ('深圳北', 'Shenzhen North', 'SZ', 'Shenzhen North station', True), ('福田', 'Futian', 'SZ', 'Futian railway station (Guangdong)', True),
    ('深圳', 'Shenzhen (Luohu)', 'SZ', 'Shenzhen railway station', True), ('光明城', 'Guangmingcheng', 'SZ', None, False),
    ('深圳坪山', 'Shenzhen Pingshan', 'SZ', None, False), ('深圳机场', 'Shenzhen Airport', 'SZ', 'Shenzhen Airport railway station', False),
    ('香港西九龍', 'Hong Kong West Kowloon', 'HK', 'Hong Kong West Kowloon railway station', True),
    ('虎门', 'Humen', 'DG', None, False), ('东莞', 'Dongguan', 'DG', 'Dongguan railway station (Guangdong)', False),
    ('东莞南', 'Dongguan South', 'DG', None, False), ('常平', 'Changping', 'DG', 'Changping railway station (Guangdong)', False),
    ('樟木头', 'Zhangmutou', 'DG', None, False),
    ('佛山西', 'Foshan West', 'FS', None, True), ('佛山', 'Foshan', 'FS', None, False), ('三水南', 'Sanshui South', 'FS', None, False),
    ('顺德', 'Shunde', 'FS', None, False), ('顺德学院', 'Shunde College', 'FS', 'Shundexueyuan railway station', False),
    ('珠海', 'Zhuhai', 'ZH', None, True), ('横琴', 'Hengqin', 'ZH', 'Hengqin railway station', False),
    ('珠海机场', 'Zhuhai Airport', 'ZH', None, False), ('中山', 'Zhongshan', 'ZS', None, False), ('中山北', 'Zhongshan North', 'ZS', None, False),
    ('江门', 'Jiangmen', 'JM', None, False), ('江门东', 'Jiangmen East', 'JM', None, False),
    ('肇庆', 'Zhaoqing', 'ZQ', None, False), ('肇庆东', 'Zhaoqing East', 'ZQ', None, False),
    ('清远', 'Qingyuan', 'QY', None, False), ('韶关', 'Shaoguan', 'SG', None, False),
    ('惠州北', 'Huizhou North', 'HZ', None, False), ('惠州南', 'Huizhou South', 'HZ', None, False),
    ('汕尾', 'Shanwei', 'SW', None, False), ('汕头', 'Shantou', 'ST', None, False), ('汕头南', 'Shantou South', 'ST', None, False),
    ('潮汕', 'Chaoshan', 'CZ', None, True), ('揭阳', 'Jieyang', 'JY', None, False), ('梅州西', 'Meizhou West', 'MZ', None, False),
    ('河源东', 'Heyuan East', 'HY', None, False), ('五华', 'Wuhua', 'MZ', None, False), ('兴宁南', 'Xingning South', 'MZ', None, False), ('阳江', 'Yangjiang', 'YJ', None, False), ('阳江北', 'Yangjiang North', 'YJ', 'Yangjiang North', False),
    ('茂名', 'Maoming', 'MM', None, False), ('茂名南', 'Maoming South', 'MM', None, False),
    ('湛江西', 'Zhanjiang West', 'ZJ', None, False), ('湛江北', 'Zhanjiang North', 'ZJ', None, False),
    ('云浮东', 'Yunfu East', 'YF', None, False),
    ('武汉', 'Wuhan', 'WH', 'Wuhan railway station', True), ('长沙南', 'Changsha South', 'CS', 'Changsha South railway station', True),
    ('郴州西', 'Chenzhou West', 'CZW', 'Chenzhou West railway station', False), ('衡阳东', 'Hengyang East', 'HYS', 'Hengyang East railway station', False),
    ('岳阳东', 'Yueyang East', 'YYE', 'Yueyang East railway station', False)]:
    rs(zh, en, c, t, big)

# Rail services: id, name, train types, minutes between trains, effective speed km/h, fare per km (¥), stations
RAIL = []
def svc(id, name, trains, every, speed, rate, stations, **kw):
    RAIL.append(dict(id=id, name=name, trains=trains, every=every, speed=speed, rate=rate, st=stations, **kw))

def table(path, start=None, end=None, drop=()):
    import parse
    segs = parse.parse(B + path)
    return segs

svc('XRL', 'Guangzhou–Shenzhen high-speed rail', 'G/D', 6, 190, 0.73,
    ['广州南', '南沙北', '虎门', '光明城', '深圳北'],
    note='The busiest, fastest link: trains roughly every 5–10 minutes from early morning to late evening. Many continue to Futian or Hong Kong West Kowloon.')
svc('XRLHK', 'High-speed rail to Futian and Hong Kong', 'G', 10, 170, 0.9,
    ['深圳北', '福田', '香港西九龍'],
    note='Cross-border trains: Hong Kong immigration and customs are both inside West Kowloon station (allow 30–45 minutes there). Passport or Home Return Permit needed.')
svc('XRLGZHK', 'Guangzhou South – Hong Kong West Kowloon (direct)', 'G', 30, 195, 0.95,
    ['广州南', '虎门', '深圳北', '福田', '香港西九龍'],
    note='Direct trains between Guangzhou South and Hong Kong (about an hour). Immigration and customs are inside West Kowloon station.')
svc('GSR', 'Guangzhou–Shenzhen railway', 'C/D', 20, 120, 0.54,
    ['广州白云', '广州', '广州东', '广州新塘', '东莞', '常平', '樟木头', '深圳'],
    note='City-centre to city-centre: Guangzhou or Guangzhou East to Shenzhen station at Luohu (next to the Luohu border crossing).')
svc('GDSB', 'Guangzhou East – Dongguan – Shenzhen North – Hong Kong', 'G/D', 30, 170, 0.6,
    ['广州东', '广州新塘', '东莞', '东莞南', '深圳北', '福田', '香港西九龍'],
    note='From Guangzhou East. About one train in three goes on to Hong Kong West Kowloon: passport or permit needed.')
svc('WUGUANG2', 'Guangzhou – Shaoguan (from Guangzhou station)', 'G', 90, 230, 0.47,
    ['广州', '广州白云', '广州北', '韶关'])
svc('SUISHEN', 'Guangzhou–Shenzhen intercity railway (Suishen)', 'C', 30, 120, 0.5,
    [x['zh'] for x in parse2.rows(B + 'rail/Guangzhou–Shenzhen_intercity_railway.wiki', end='深圳机场')],   # 西乡, 宝安, 前海 (at the metro's 前海湾) are to open around the end of 2026, 皇岗口岸 later: add them then
    note='Runs from north-east Guangzhou through Dongguan to Shenzhen Airport (T3).')
svc('GZZH', 'Guangzhou–Zhuhai intercity railway', 'C', 15, 150, 0.57,
    ['广州南', '北滘', '顺德', '顺德学院', '容桂', '南头', '小榄', '中山北', '中山', '南朗', '翠亨', '珠海北',   # 碧江 and 东升: no trains since 2020-21
     '唐家湾', '明珠', '前山', '珠海',
     '湾仔北', '十字门', '横琴', '珠海长隆', '三灶东', '珠海机场'],
    note='Many trains run on past Zhuhai station to Hengqin (for Macau) and Zhuhai Airport. Zhuhai station is next to the Gongbei border crossing to Macau.')
svc('GZJM', 'Guangzhou–Zhuhai intercity railway (Jiangmen branch)', 'C', 40, 150, 0.57,
    ['广州南', '顺德', '顺德学院', '容桂', '小榄', '古镇', '江海', '江门东', '礼乐', '新会', '江门'])
svc('JZR', 'Guangzhou – Jiangmen – Zhanjiang railway', 'D', 60, 170, 0.52,
    ['广州南', '顺德', '小榄', '江门', '台山', '开平南', '恩平', '阳江', '阳西', '马踏', '电白', '茂名', '吴川', '湛江西'],
    note='West coast line via Jiangmen, Yangjiang and Maoming.')
svc('GZHZ', 'Zhaoqing – Foshan – Dongguan – Huizhou intercity railway', 'C', 30, 120, 0.45,
    ['肇庆', '端州', '鼎湖山', '鼎湖东', '四会', '大旺', '云东海', '三水北', '狮山北', '狮山', '佛山西', '张槎', '顺德北', '北滘西', '陈村', '番禺',
     '广州长隆', '东环', '官桥北', '广州莲花山', '麻涌', '东莞西', '道滘', '西平西', '东城南', '寮步', '松山湖北', '大朗镇', '常平南', '常平东',
     '樟木头东', '银瓶', '沥林北', '陈江南', '惠环', '龙丰', '西湖东', '云山', '小金口', '惠州北'],
    note='One long intercity line across the Pearl River Delta. Not every train runs the whole way: check the destination on the board.')
svc('GZQY', 'Guangzhou–Qingyuan intercity railway', 'C', 30, 120, 0.45,
    ['广州白云', '白云湖', '江高', '神山', '花都', '乐同', '狮岭', '银盏', '龙塘镇', '清城', '燕湖', '洲心', '飞霞'])
svc('GZDH', 'Guangzhou East Ring intercity railway (Baiyun Airport)', 'C', 15, 120, 0.66,
    ['花都', '花城街', '花山镇', '白云机场北', '白云机场东', '竹料', '帽峰山', '大源', '龙洞', '岑村', '科韵路', '琶洲', '广州大学城', '大石东', '番禺'],   # 白云机场南: closed since 7 May 2026 with Terminal 1
    note='The railway to Baiyun Airport: Baiyun Airport East (白云机场东) is Terminal 3, Baiyun Airport North (白云机场北) is Terminal 2. Fast trains skip some stations: check the board.')
svc('GZPL', 'Pazhou – Lianhuashan intercity railway', 'C', 30, 120, 0.66, ['琶洲', '深井', '化龙', '广州莲花山'],
    note='Trains come from Baiyun Airport or Huadu and run on towards Dongguan and Huizhou. Fast trains stop only at Pazhou and Guangzhou Lianhuashan: check the board.')
svc('WUGUANG', 'Wuhan–Guangzhou high-speed railway (north)', 'G', 15, 230, 0.47,
    ['广州南', '广州北', '清远', '英德西', '韶关', '乐昌东'],
    note='Northbound trains to Shaoguan continue to Changsha, Wuhan and Beijing.')
svc('GUIGUANG', 'Guiyang–Guangzhou high-speed railway (west)', 'G/D', 15, 200, 0.4,
    ['广州南', '佛山西', '三水南', '肇庆东', '广宁', '怀集'])
svc('NANGUANG', 'Nanning–Guangzhou high-speed railway (west)', 'D', 20, 200, 0.39,
    ['广州南', '佛山西', '三水南', '肇庆东', '云浮东', '南江口', '郁南'])
svc('GUANGZHAN', 'Guangzhou–Zhanjiang high-speed railway', 'G', 45, 250, 0.59,
    ['广州新塘', '广州', '佛山', '新兴南', '阳春东', '阳江北', '马踏', '茂名南', '吴川', '湛江北'],   # 佛肇 is being built; 阳西 has no trains on this line yet (JZR stops there)
    note='Trains leave from Guangzhou railway station (not Guangzhou South).')
svc('GUANGSHAN', 'Guangzhou – Shanwei – Shantou high-speed railway', 'G', 40, 230, 0.58,
    ['广州东', '广州新塘', '增城', '罗浮山', '博罗', '惠州南', '惠东', '汕尾', '陆丰南', '陆丰东', '惠来', '潮南', '汕头南', '汕头'])
svc('XIASHEN', 'Xiamen–Shenzhen railway (east coast)', 'G/D', 15, 210, 0.42,
    ['深圳北', '深圳坪山', '惠州南', '汕尾', '陆丰', '普宁', '潮阳', '潮汕', '饶平'],
    note='East coast line to Shanwei and the Chaoshan region (Shantou, Chaozhou, Jieyang). Trains continue to Xiamen.')
svc('SHANTOU', 'Shenzhen – Chaoshan – Shantou', 'G/D', 30, 200, 0.42,
    ['深圳北', '汕尾', '陆丰', '潮汕', '汕头'],
    note='To Shantou station in the city. Chaoshan station is near Chaozhou, 25 km from Shantou.')
svc('GZCS', 'Guangzhou South – Chaoshan (via Shenzhen North)', 'G', 30, 210, 0.46,
    ['广州南', '虎门', '深圳北', '惠州南', '汕尾', '普宁', '潮汕'])
svc('GANSHEN', 'Ganzhou–Shenzhen high-speed railway', 'G', 40, 250, 0.55,
    ['深圳北', '东莞南', '惠州北', '博罗北', '河源东', '河源北', '龙川西'])
svc('MEILONG', 'Shenzhen – Heyuan – Meizhou high-speed railway', 'G', 60, 220, 0.5,
    ['深圳北', '惠州北', '河源东', '龙川西', '五华', '兴宁南', '梅州西'],
    note='Shenzhen North to Meizhou West in about 2 hours. Some trains start at Futian or Shenzhen station instead.')
svc('GZMZ', 'Guangzhou – Heyuan – Meizhou high-speed railway', 'G/D', 40, 220, 0.54,
    ['广州', '广州东', '广州新塘', '增城', '罗浮山', '惠州北', '河源东', '龙川西', '五华', '兴宁南', '梅州西'],
    note='Trains to Heyuan and Meizhou leave from Guangzhou station, Guangzhou East or Xintang: check your ticket.')
svc('MEISHAN', 'Meizhou–Chaoshan high-speed railway', 'G/D', 60, 200, 0.47,
    ['潮汕', '揭阳机场', '揭阳', '丰顺东', '建桥', '畲江北', '梅州西'])

# national high-speed rail between regions (packs/CNR.json): tools/rail_cn.py
import rail_cn as RC
RC_NEW = [zh for zh, *_ in RC.STATIONS if zh not in R]   # placed from OpenStreetMap (coords_rail_cn.json)
for zh, en, c, big in RC.STATIONS:
    if zh not in R: rs(zh, en, c, None, big)
for sid, name, tr, every, sp, rate, st, note in RC.SERVICES:
    svc(sid, name, tr, every, sp, rate, st, note=note)

# names and cities for stations that appear in services but not in R above
EXTRA = {
 '碧江': ('Bijiang', 'FS'), '北滘': ('Beijiao', 'FS'), '容桂': ('Ronggui', 'FS'), '南头': ('Nantou', 'ZS'), '小榄': ('Xiaolan', 'ZS'),
 '东升': ('Dongsheng', 'ZS'), '南朗': ('Nanlang', 'ZS'), '翠亨': ('Cuiheng', 'ZS'), '珠海北': ('Zhuhai North', 'ZH'), '唐家湾': ('Tangjiawan', 'ZH'),
 '明珠': ('Mingzhu', 'ZH'), '前山': ('Qianshan', 'ZH'), '湾仔北': ('Wanzai North', 'ZH'), '十字门': ('Shizimen', 'ZH'), '珠海长隆': ('Zhuhai Changlong', 'ZH'),
 '三灶东': ('Sanzao East', 'ZH'), '古镇': ('Guzhen', 'ZS'), '江海': ('Jianghai', 'JM'), '礼乐': ('Liyue', 'JM'), '新会': ('Xinhui', 'JM'),
 '台山': ('Taishan', 'JM'), '开平南': ('Kaiping South', 'JM'), '恩平': ('Enping', 'JM'), '阳西': ('Yangxi', 'YJ'), '马踏': ('Mata', 'MM'),
 '电白': ('Dianbai', 'MM'), '吴川': ('Wuchuan', 'ZJ'), '端州': ('Duanzhou', 'ZQ'), '鼎湖山': ('Dinghushan', 'ZQ'), '鼎湖东': ('Dinghu East', 'ZQ'),
 '四会': ('Sihui', 'ZQ'), '大旺': ('Dawang', 'ZQ'), '云东海': ('Yundonghai', 'FS'), '三水北': ('Sanshui North', 'FS'), '狮山北': ('Shishan North', 'FS'),
 '狮山': ('Shishan', 'FS'), '张槎': ('Zhangcha', 'FS'), '顺德北': ('Shunde North', 'FS'), '北滘西': ('Beijiao West', 'FS'), '陈村': ('Chencun', 'FS'),
 '广州长隆': ('Guangzhou Changlong', 'GZ'), '东环': ('Donghuan', 'GZ'), '官桥北': ('Guanqiao North', 'GZ'), '广州莲花山': ('Guangzhou Lianhuashan', 'GZ'),
 '麻涌': ('Machong', 'DG'), '东莞西': ('Dongguan West', 'DG'), '道滘': ('Daojiao', 'DG'), '西平西': ('Xiping West', 'DG'), '东城南': ('Dongcheng South', 'DG'),
 '寮步': ('Liaobu', 'DG'), '松山湖北': ('Songshanhu North', 'DG'), '大朗镇': ('Dalang Town', 'DG'), '常平南': ('Changping South', 'DG'),
 '常平东': ('Changping East', 'DG'), '樟木头东': ('Zhangmutou East', 'DG'), '银瓶': ('Yinping', 'DG'), '沥林北': ('Lilin North', 'HZ'),
 '陈江南': ('Chenjiang South', 'HZ'), '惠环': ('Huihuan', 'HZ'), '龙丰': ('Longfeng', 'HZ'), '西湖东': ('Xihu East', 'HZ'), '云山': ('Yunshan', 'HZ'),
 '小金口': ('Xiaojinkou', 'HZ'), '白云湖': ('Baiyunhu', 'GZ'), '江高': ('Jianggao', 'GZ'), '花都': ('Huadu', 'GZ'), '乐同': ('Letong', 'GZ'),
 '狮岭': ('Shiling', 'GZ'), '银盏': ('Yinzhan', 'QY'), '龙塘镇': ('Longtangzhen', 'QY'), '燕湖': ('Yanhu', 'QY'), '洲心': ('Zhouxin', 'QY'),
 '飞霞': ('Feixia', 'QY'), '清城': ('Qingcheng', 'QY'), '神山': ('Shenshan', 'GZ'), '花城街': ('Huachengjie', 'GZ'), '花山镇': ('Huashanzhen', 'GZ'),
 '白云机场北': ('Baiyun Airport North (T2)', 'GZ'), '白云机场东': ('Baiyun Airport East (T3)', 'GZ'), '帽峰山': ('Maofengshan', 'GZ'), '大源': ('Dayuan', 'GZ'),
 '龙洞': ('Longdong', 'GZ'), '岑村': ('Cencun', 'GZ'), '科韵路': ('Keyun Lu', 'GZ'), '琶洲': ('Pazhou', 'GZ'), '广州大学城': ('Guangzhou Higher Education Mega Center', 'GZ'),
 '大石东': ('Dashi East', 'GZ'), '深井': ('Shenjing', 'GZ'), '化龙': ('Hualong', 'GZ'), '英德西': ('Yingde West', 'QY'), '乐昌东': ('Lechang East', 'SG'), '广宁': ('Guangning', 'ZQ'), '怀集': ('Huaiji', 'ZQ'),
 '南江口': ('Nanjiangkou', 'YF'), '郁南': ('Yunan', 'YF'), '佛肇': ('Fozhao', 'ZQ'), '新兴南': ('Xinxing South', 'YF'), '阳春东': ('Yangchun East', 'YJ'),
 '罗浮山': ('Luofushan', 'HZ'), '博罗': ('Boluo', 'HZ'), '惠东': ('Huidong', 'HZ'), '深汕': ('Shenshan', 'SW'), '陆丰南': ('Lufeng South', 'SW'),
 '陆丰东': ('Lufeng East', 'SW'), '惠来': ('Huilai', 'JY'), '潮南': ('Chaonan', 'ST'), '陆丰': ('Lufeng', 'SW'), '普宁': ('Puning', 'JY'),
 '潮阳': ('Chaoyang', 'ST'), '饶平': ('Raoping', 'CZ'), '博罗北': ('Boluo North', 'HZ'), '河源北': ('Heyuan North', 'HY'), '龙川西': ('Longchuan West', 'HY'),
 '揭阳机场': ('Jieyang Airport', 'JY'), '丰顺东': ('Fengshun East', 'MZ'), '建桥': ('Jianqiao', 'MZ'), '畲江北': ('Shejiang North', 'MZ'),
}
TITLES = {'惠州南': 'Huizhou South railway station (Guangzhou–Shanwei HSR)', '惠东': 'Huidong railway station (Guangzhou–Shanwei HSR)',
          '深汕': 'Shenshan railway station (Shanwei)', '台山': 'Taishan railway station (Guangdong)', '吴川': 'Wuchuan railway station (Guangdong)',
          '顺德': 'Shunde railway station', '中山': 'Zhongshan railway station'}
for s in RAIL:
    for z in s['st']:
        if z not in R:
            if z in EXTRA:
                en, c = EXTRA[z]
            else:
                # Suishen stations come with English names from the article
                en = next((x['en'] for x in parse2.rows(B + 'rail/Guangzhou–Shenzhen_intercity_railway.wiki') if x['zh'] == z), z)
                c = 'GZ' if z in ('竹料', '钟落潭东', '九佛', '佛塱', '新龙', '镇龙', '永宁北', '永宁南', '新塘南') else ('SZ' if z in ('沙井西', '福海西', '深圳机场北', '西乡', '宝安', '前海', '皇岗口岸') else 'DG')
            rs(z, en, c, TITLES.get(z))

# Cross-system walking links not found by name or distance: (station id A, station id B, minutes, kind, note)
LINKS = [
    ('HK:羅湖', 'SZ:罗湖', 30, 'border', 'Lo Wu / Luohu border crossing: Hong Kong and mainland immigration, about 20–40 minutes. Passport or permit needed.'),
    ('HK:落馬洲', 'SZ:福田口岸', 30, 'border', 'Lok Ma Chau / Futian border crossing: Hong Kong and mainland immigration, about 20–40 minutes. Passport or permit needed.'),
    ('R:香港西九龍', 'HK:柯士甸', 8, 'walk', 'West Kowloon station is connected to Austin station by an underground walkway.'),
    ('R:香港西九龍', 'HK:九龍', 12, 'walk', 'Walk through Elements mall / the footbridges to Kowloon station.'),
    ('WH:汉口火车站', 'WH:汉口站北广场', 8, 'walk', 'Line 2 is under the south square of Hankou station, Line 12 under the north square: walk through the station concourse.'),
    ('WH:武昌火车站', 'WH:武昌站东广场', 7, 'walk', 'Lines 4 and 7 are on the west side of Wuchang station, Lines 11 and 12 on the east side.'),
    # no rail link: a taxi (or local bus) to the nearest station, so these lines can still be reached
    ('R:淮安东', 'HUA:古末口', 18, 'taxi', 'The tram does not reach Huai’an East station.'),
    ('TJ:东海路', 'TJ:北塘', 18, 'taxi', 'Line Z4 does not meet the other lines yet.'),
    ('NJ:林场', 'NJ:汊河', 22, 'taxi', 'The Ningchu line does not meet the Nanjing Metro.'),
    ('R:贵阳东', 'GY:北京路', 30, 'taxi', 'No metro reaches Guiyang East station.'),
    ('R:昆山南', 'SUZ:玉山广场', 14, 'taxi', 'Line 11 does not stop at Kunshan South station.'),
    # changing between two big railway stations in one city (works without the city's metro download)
    ('R:长沙南', 'R:长沙', 35, 'xfer', 'Changsha Metro Line 2 runs between the two stations (长沙火车南站 – 长沙火车站), about 20 minutes.'),
    ('R:昆明', 'R:昆明南', 55, 'xfer', 'Kunming Metro Line 1 runs between Kunming station (昆明火车站) and Kunming South (昆明南火车站), about 45 minutes.'),
    ('R:武汉', 'R:汉口', 55, 'xfer', 'Wuhan Metro: Line 4 to Yuanlin Road (园林路), then Line 12 to Hankou station, about 45 minutes.'),
    ('R:福州', 'R:福州南', 55, 'xfer', 'Fuzhou Metro Line 1 runs between the two stations, about 45 minutes.'),
    ('R:天津', 'R:天津南', 45, 'xfer', 'Tianjin Metro Line 3 runs between the two stations, about 35 minutes.'),
    ('R:无锡', 'R:无锡东', 45, 'xfer', 'Wuxi Metro: Line 3 to Jinghai (靖海), then Line 2, about 35 minutes.'),
    ('R:常州', 'R:常州北', 32, 'xfer', 'Changzhou Metro Line 1 runs between the two stations, about 20 minutes.'),
    ('R:镇江', 'R:镇江南', 22, 'xfer', 'No metro runs between the two stations: a taxi takes about 15 minutes.'),
    ('R:杭州东', 'R:杭州西', 38, 'xfer', 'Hangzhou Metro Line 19 runs between the two stations, about 25 minutes.'),
    ('R:重庆北', 'R:重庆西', 52, 'xfer', 'Chongqing’s Loop Line runs between the two stations, about 40 minutes.'),
    ('R:桂林北', 'R:桂林', 30, 'xfer', 'A taxi between the two stations takes about 20 minutes; trains between them are few.'),
    ('R:桂林北', 'R:桂林西', 25, 'xfer', 'No metro runs between the two stations: a taxi takes about 15 minutes.'),
    ('R:海口', 'R:海口东', 45, 'xfer', 'A taxi between the two stations takes about 35 minutes; trains between them are few.'),
    ('R:北京南', 'R:北京西', 35, 'xfer', 'Beijing Subway: Line 4 to Caishikou (菜市口), then Line 7, about 25 minutes.'),
    ('R:北京北', 'R:北京朝阳', 52, 'xfer', 'Beijing Subway: Line 2 from Xizhimen (西直门) to Dongsi Shitiao (东四十条), then Line 3, about 40 minutes.'),
    ('R:沈阳', 'R:沈阳北', 28, 'xfer', 'Shenyang Metro: Line 1 to Taiyuanjie (太原街), then Line 4, about 15 minutes.'),
    ('R:贵阳北', 'R:贵阳东', 35, 'xfer', 'No metro runs between the two stations: a taxi takes about 25 minutes.'),
    ('R:北京北', 'R:北京南', 50, 'xfer', 'Beijing Subway Line 4 runs from Xizhimen (西直门, beside Beijing North) to Beijing South (北京南站), about 35 minutes.'),
    ('R:北京北', 'R:北京西', 45, 'xfer', 'Beijing Subway: Line 4 from Xizhimen (西直门) to National Library (国家图书馆), then Line 9 to Beijing West (北京西站), about 30 minutes.'),
    ('R:北京朝阳', 'R:北京南', 65, 'xfer', 'By subway with changes, or a taxi of about 50 minutes (much longer at rush hour).'),
    ('R:北京朝阳', 'R:北京西', 70, 'xfer', 'By subway with changes, or a taxi of about 55 minutes (much longer at rush hour).'),
    ('R:上海', 'R:上海虹桥', 55, 'xfer', 'Shanghai Metro: Line 1 to People’s Square (人民广场), then Line 2 to Hongqiao Railway Station (虹桥火车站), about 45 minutes.'),
    ('R:南京', 'R:南京南', 40, 'xfer', 'Nanjing Metro Line 1 runs between Nanjing station (南京站) and Nanjing South (南京南站), about 30 minutes.'),
    ('R:天津', 'R:天津西', 30, 'xfer', 'Tianjin Metro: Line 2 to Xinanjiao (西南角), then Line 1, about 20 minutes.'),
    ('R:天津南', 'R:天津西', 50, 'xfer', 'Tianjin Metro: Line 3 to Hongqi Nanlu (红旗南路), then Line 6, about 40 minutes.'),
    ('R:北京', 'R:北京南', 30, 'xfer', 'Beijing Subway: Line 2 to Xuanwumen (宣武门), then Line 4, about 20 minutes.'),
    ('R:北京', 'R:北京西', 38, 'xfer', 'Beijing Subway: Line 2 to Qianmen (前门), Line 8 to Zhushikou (珠市口), then Line 7, about 30 minutes.'),
    ('R:北京', 'R:北京朝阳', 35, 'xfer', 'Beijing Subway: Line 2 to Dongsi Shitiao (东四十条), then Line 3, about 25 minutes.'),
    ('R:哈尔滨', 'R:哈尔滨西', 42, 'xfer', 'Harbin Metro: Line 2 to Renmin Guangchang (人民广场), then Line 3, about 35 minutes.'),
    ('R:成都东', 'R:成都南', 30, 'xfer', 'Chengdu Metro Line 7 runs between the two stations, about 15 minutes.'),
    ('R:合肥', 'R:合肥南', 32, 'xfer', 'Hefei Metro Line 1 runs between the two stations, about 20 minutes.'),
    ('R:合肥西', 'R:合肥南', 45, 'xfer', 'Hefei Metro: Line 3, Line 6, then Line 5, about 35 minutes; a taxi takes about 25.'),
    ('R:济南', 'R:济南西', 35, 'xfer', 'A taxi takes about 25 minutes. By metro: Line 2 from Jinanzhan Bei (济南站北) to Lashan (腊山), then Line 4, about 45 minutes. Some trains stop at both.'),
    ('R:济南', 'R:济南东', 45, 'xfer', 'A taxi takes about 35 minutes. By metro: Line 2 from Jinanzhan Bei (济南站北) to Bajianpu (八涧堡), then Line 3, about 55 minutes.'),
    ('R:济南东', 'R:济南西', 65, 'xfer', 'Jinan Metro: Line 3 to Bajianpu (八涧堡), Line 2 to Lashan (腊山), then Line 4, about an hour.'),
    ('R:兰州', 'R:兰州西', 37, 'xfer', 'Lanzhou Metro: Line 2 to Dongfanghong Square (东方红广场), then Line 1, about 25 minutes.'),
    ('R:南宁', 'R:南宁东', 42, 'xfer', 'Nanning Metro Line 1 runs between the two stations, about 30 minutes.'),
    ('R:南通', 'R:南通西', 54, 'xfer', 'Nantong Metro: Line 2 to Heping Bridge (和平桥), then Line 1, about 45 minutes.'),
    ('R:郑州', 'R:郑州东', 34, 'xfer', 'Zhengzhou Metro Line 1 runs between the two stations, about 25 minutes.'),
    ('R:长春', 'R:长春西', 38, 'xfer', 'Changchun Metro: Line 3 to Jiefang Bridge (解放桥), then Line 2, about 25 minutes.'),
    ('R:重庆东', 'R:重庆北', 50, 'xfer', 'Chongqing Metro: Line 6 to Wulidian (五里店), then the Loop Line, about 40 minutes.'),
    ('R:重庆东', 'R:重庆西', 66, 'xfer', 'Chongqing Metro: Line 6 to Shangxinjie (上新街), then the Loop Line, about 55 minutes.'),
    ('R:西安东', 'R:西安北', 62, 'xfer', 'Xi’an Metro: Line 5 to Nanshaomen (南稍门), then Line 2, about 55 minutes. Some trains stop at both.'),
    ('R:南昌东', 'R:南昌西', 66, 'xfer', 'Nanchang Metro Line 2 runs between the two stations, about an hour; a taxi takes about 40 minutes.'),
    ('R:上海南', 'R:上海虹桥', 45, 'xfer', 'Shanghai Metro: Line 3 to Hongqiao Road (虹桥路), then Line 10 to Hongqiao Railway Station (虹桥火车站), about 40 minutes.'),
    ('R:上海南', 'R:上海', 40, 'xfer', 'Shanghai Metro Line 1 runs between the two stations, about 30 minutes.'),
    ('R:厦门', 'R:厦门北', 60, 'xfer', 'Xiamen Metro: Line 3 to Torch Hi-tech Park (火炬园), then Line 1, about 50 minutes.'),
    ('R:宜昌东', 'R:宜昌北', 30, 'xfer', 'No metro runs between the two stations: a taxi takes about 20 minutes.'),
    ('R:潍坊', 'R:潍坊北', 35, 'xfer', 'No metro runs between the two stations: a taxi takes about 25 minutes.'),
    ('R:赣州', 'R:赣州西', 32, 'xfer', 'No metro runs between the two stations: a taxi takes about 25 minutes.'),
    ('R:湖州', 'R:湖州东', 35, 'xfer', 'No metro runs between the two stations: a taxi takes about 25 minutes.'),
    ('R:扬州', 'R:扬州东', 38, 'xfer', 'No metro runs between the two stations: a taxi takes about 30 minutes.'),
    ('R:台州', 'R:台州西', 30, 'xfer', 'No metro runs between the two stations: a taxi takes about 20 minutes.'),
    ('R:桂林', 'R:桂林西', 30, 'xfer', 'No metro runs between the two stations: a taxi takes about 20 minutes.'),
    ('R:苏州', 'R:苏州南', 60, 'xfer', 'A taxi between the two stations takes about 50 minutes.'),
    ('R:苏州', 'R:苏州北', 30, 'xfer', 'Suzhou Metro Line 2 runs between Suzhou station (苏州火车站) and Suzhou North (苏州北站), about 20 minutes.'),
    ('GZ:地铁香雪站', 'GZ:香雪', 6, 'walk', 'Huangpu trams: the Metro Xiangxue stop is beside Line 6’s Xiangxue station.'),
    # stations with another name that people change between on foot, too far apart for the 300 m rule in build_region.py
    ('HK:香港', 'HK:中環', 8, 'walk', 'Hong Kong station and Central station are joined by an underground walkway: follow the signs, about 7 minutes.'),
    ('HK:尖沙咀', 'HK:尖東', 8, 'walk', 'Tsim Sha Tsui and East Tsim Sha Tsui are joined by underground walkways: follow the signs, about 7 minutes.'),
    ('SZ:红树湾', 'SZ:红树湾南', 8.5, 'walk', ''),
    ('SZ:民乐', 'SZ:梅林关', 10, 'walk', ''),
    ('R:清远', 'R:洲心', 8, 'walk', ''),          # side by side: 0.2 and 0.3 km
    ('R:肇庆东', 'R:鼎湖东', 9, 'walk', ''),
    ('R:沙井西', 'SZ:蚝乡', 16, 'walk', ''),
    ('GZ:中大', 'GZ:中大南门', 9.5, 'walk', ''),
    ('GZ:冼村', 'GZ:黄埔大道', 9, 'walk', ''),
    ('WH:武汉火车站', 'WH:武汉站西广场', 8, 'walk', 'Wuhan station: Line 4 is underneath the station, Line 19 under the west square.'),
    ('JN:济南西站', 'JN:济南西站西广场', 9, 'walk', 'Jinan West station: Line 1 is on the east side, Line 4 under the west square. Walk through the station.'),
    ('R:大石东', 'GZ:大石', 6, 'rail', ''),
    ('R:济南', 'JN:济南站北', 14, 'rail', 'Line 2’s Jinanzhan Bei station (济南站北) is about 1 km from Jinan railway station, on its north side: about 12 minutes on foot, or a short taxi ride.'),
    ('R:番禺', 'GZ:广州南站', 10, 'rail', 'Panyu intercity station is beside Guangzhou South station: follow the signs.'),
    ('WH:光谷四路', 'WH:高新大道', 8, 'walk', 'Optics Valley Sky Train: Gaoxin Avenue station is a short walk from Line 11’s Guanggu 4th Road station.'),
    ('WH:武汉站西广场', 'WH:武汉站东广场', 10, 'walk', 'Wuhan station: Line 5 is under the east square, Line 19 under the west square, Line 4 underneath the station.'),
    ('HGH:姑娘桥', 'SX:姑娘桥', 4, 'walk', 'Guniangqiao: Hangzhou Line 5 and Shaoxing Line 1 share the station. Change trains and pay again: each city has its own ride code.'),
    ('SH:花桥', 'SUZ:花桥', 4, 'walk', 'Huaqiao: Shanghai Line 11 and Suzhou Line 11 share the station. Change trains and pay again: each city has its own ride code.'),
    ('R:横琴', 'MO:橫琴', 20, 'border', 'Hengqin port: one joint inspection for leaving the mainland and entering Macau, about 15–30 minutes. Passport or permit needed.'),
]

# ---------- Ferries and the Hong Kong–Zhuhai–Macao Bridge shuttle bus ----------
# Terminals: id -> en, zh, city, [lat, lon], board minutes (check-in, immigration), alight minutes (immigration)
TERM = {
    'T:港澳碼頭': ('Hong Kong–Macau Ferry Terminal (Sheung Wan)', '港澳碼頭', 'HK', [22.2887, 114.1517], 30, 10),
    'T:外港碼頭': ('Macau Outer Harbour Ferry Terminal', '外港碼頭', 'MO', [22.1972, 113.5591], 25, 15),
    'T:氹仔客運碼頭': ('Taipa Ferry Terminal', '氹仔客運碼頭', 'MO', [22.1646, 113.5762], 25, 15),
    'T:蛇口邮轮中心': ('Shekou Cruise Centre (ferry terminal)', '蛇口邮轮中心', 'SZ', [22.4836, 113.9128], 35, 15),
    'T:香港口岸': ('HZMB Hong Kong Port', '港珠澳大橋香港口岸', 'HK', [22.3206, 113.9468], 20, 10),
    'T:珠海口岸': ('HZMB Zhuhai Port', '港珠澳大桥珠海口岸', 'ZH', [22.2115, 113.5778], 20, 20),
    'T:澳門口岸': ('HZMB Macau Port', '港珠澳大橋澳門口岸', 'MO', [22.2074, 113.5806], 20, 20),
}
# id, name, mode, minutes between departures, ride minutes, fare text, terminals, note
BOATBUS = [
    ('HZMBZ', 'Bridge shuttle bus: Hong Kong ⇄ Zhuhai', 'bus', 10, 45, 'HK$65 / ¥60', ['T:香港口岸', 'T:珠海口岸'],
     'The gold shuttle buses (金巴) cross the Hong Kong–Zhuhai–Macao Bridge around the clock, every 5–15 minutes. Immigration at both ends. Passport or permit needed.'),
    ('HZMBM', 'Bridge shuttle bus: Hong Kong ⇄ Macau', 'bus', 10, 45, 'HK$65 / MOP 65', ['T:香港口岸', 'T:澳門口岸'],
     'The gold shuttle buses (金巴) cross the Hong Kong–Zhuhai–Macao Bridge around the clock, every 5–15 minutes. Immigration at both ends. Passport or permit needed.'),
    ('FHKMO', 'Ferry: Hong Kong (Sheung Wan) ⇄ Macau Outer Harbour', 'ferry', 30, 60, 'HK$175', ['T:港澳碼頭', 'T:外港碼頭'],
     'TurboJET ferries, about every 30–60 minutes in the daytime; fewer at night. Buy at the terminal or online; immigration before boarding and on arrival.'),
    ('FHKTP', 'Ferry: Hong Kong (Sheung Wan) ⇄ Taipa', 'ferry', 60, 60, 'HK$175', ['T:港澳碼頭', 'T:氹仔客運碼頭'],
     'Cotai Water Jet ferries, roughly hourly. Taipa Ferry Terminal is next to the Taipa Ferry Terminal light-rail stop.'),
    ('FSKMO', 'Ferry: Shekou ⇄ Macau Outer Harbour', 'ferry', 120, 60, '¥220', ['T:蛇口邮轮中心', 'T:外港碼頭'],
     'A few sailings a day: check the timetable. Shekou also has ferries to Hong Kong Airport, for flying passengers only.'),
]
# Bus or taxi on the Macau peninsula (the light rail does not reach it yet)
MOCITY = [('MO:關閘', 'Barrier Gate (Portas do Cerco)', '關閘', [22.2153, 113.5493]),
          ('MO:澳門口岸', 'HZMB Macau Port bus terminus', '澳門口岸巴士站', [22.2081, 113.5796]),
          ('MO:外港碼頭', 'Outer Harbour Ferry Terminal bus stop', '外港碼頭巴士站', [22.1965, 113.5585]),
          ('MO:新馬路', 'Senado Square (city centre)', '新馬路', [22.1937, 113.5398]),
          ('MO:媽閣', None, None, None)]
LINKS += [
    ('T:港澳碼頭', 'HK:上環', 6, 'walk', 'The ferry terminal is in Shun Tak Centre, above Sheung Wan station (exit D).'),
    ('T:氹仔客運碼頭', 'MO:氹仔碼頭', 3, 'walk', 'The light-rail stop is next to the ferry terminal.'),
    ('T:外港碼頭', 'MO:外港碼頭', 2, 'walk', ''),
    ('T:澳門口岸', 'MO:澳門口岸', 3, 'walk', ''),
    ('T:蛇口邮轮中心', 'SZ:太子湾', 8, 'walk', 'Walk from Taiziwan station to the Shekou Cruise Centre.'),
    ('T:香港口岸', 'HK:東涌', 15, 'bus', 'Bus B6 between Tung Chung station and the bridge’s Hong Kong Port, about 15 minutes; bus B4 goes to the airport.'),
    ('T:香港口岸', 'HK:機場', 15, 'bus', 'Bus B4 runs between the bridge’s Hong Kong Port and the airport, about 10 minutes.'),
    ('HK:東涌', 'HK:機場', 15, 'bus', 'Bus S1 runs between Tung Chung station and the airport, about 10 minutes.'),
    ('T:珠海口岸', 'R:珠海', 25, 'bus', 'Bus or taxi between the bridge’s Zhuhai Port and Gongbei / Zhuhai station, about 20–30 minutes.'),
    ('R:珠海', 'MO:關閘', 30, 'border', 'Gongbei / Barrier Gate (拱北 / 關閘) border crossing, a short walk from Zhuhai station: mainland and Macau immigration, about 20–40 minutes (busy at weekends). Passport or permit needed.'),
]


# ---------- cities made by tools/city_wikidata.py (source/cities/<CODE>.json) ----------
# Fixes that must survive a fresh download live in pack_meta.CITIES[code]['fix']:
#   {'LINE_ID': {'drop': [zh, …], 'add': [[after_zh (None: at the start), {'zh', 'en', 'll'} or a zh name of the city], …], 'rename': {zh: [new_zh, new_en]}, 'skip': True,
#                'seq': [zh or {'zh','en','ll'}, …]  (the whole station order, e.g. to take a branch out)},
#    '+': {'NEW_ID': {'name', 'zh', 'from': LINE_ID (colour, kind), 'seq': [...]}}}   (extra lines, e.g. a branch)
#    'en': {zh: English name}, 'names': {zh: [new_zh, new_en]}   (for every line of the city)
# A zh name in 'seq' can be any station of the city. A station listed twice in a row is kept once.
import glob, json as _json, pack_meta as _PM
_have = {m['city'] for m in METRO}
def _dedup(st):
    out = []
    for s in st:
        if not out or out[-1]['zh'] != s['zh']: out.append(s)
    return out
_srcs = []
for _f in sorted(glob.glob(B + 'cities/*.json')):
    if _f.endswith('.osm.json'): continue
    _C = _json.load(open(_f)); _code = _C.get('code')
    if _code in _have or _code not in _PM.CITIES: continue
    _srcs.append((_code, _C, _PM.CITIES[_code].get('fix', {})))
for _code in sorted(_have | {'GZ', 'SZ', 'FS', 'DG', 'HK', 'MO'}):    # built-in cities (their main lines come from data.json or METRO): only their OpenStreetMap-made lines go through here
    if os.path.exists(B + f'cities/{_code}.osm.json'):
        _srcs.append((_code, {'lines': []}, (_PM.CITIES.get(_code) or {}).get('fix') or _PM.BASEFIX.get(_code, {})))
for _code, _C, _fix in _srcs:
    if os.path.exists(B + f'cities/{_code}.osm.json'):          # lines made from OpenStreetMap (tools/osm_line.py)
        _C['lines'] += _json.load(open(B + f'cities/{_code}.osm.json'))['lines']
    _pool = {}
    for _l in _C['lines']:
        for s in _l['st']: _pool.setdefault(s['zh'], s)
    _seq = lambda q: [dict(_pool[z]) if isinstance(z, str) else dict(z) for z in q]
    _byid = {l['id']: l for l in _C['lines']}
    for _nid, _n in _fix.get('+', {}).items():
        _src = _byid[_n['from']]
        _C['lines'].append(dict(id=_nid, name=_n['name'], color=_n.get('color', _src['color']), st=_seq(_n['seq']),
                                **{k: _src[k] for k in ('kind',) if k in _src}))
    for _l in _C['lines']:
        _x = _fix.get(_l['id'], {})
        if _x.get('skip'): continue
        _st = _seq(_x['seq']) if 'seq' in _x else [dict(s) for s in _l['st'] if s['zh'] not in _x.get('drop', ())]
        for _old, (_nz, _ne) in _x.get('rename', {}).items():
            for s in _st:
                if s['zh'] == _old: s['zh'], s['en'] = _nz, _ne
        for s in _st:
            if s['zh'] in _fix.get('names', {}): s['zh'], s['en'] = _fix['names'][s['zh']]   # city-wide renames: {'names': {zh: [zh, en]}}
            if s['zh'] in _fix.get('en', {}): s['en'] = _fix['en'][s['zh']]     # city-wide English names: {'en': {zh: en}}
        for _after, _new in _x.get('add', []):
            _st.insert([s['zh'] for s in _st].index(_after) + 1 if _after else 0, dict(_pool[_new]) if isinstance(_new, str) else dict(_new))
        add(_code, _l['id'], _x.get('name', _l['name']), _x.get('color', _l['color']).lstrip('#'), _dedup(_st),
            **{**{k: _l[k] for k in ('loop', 'note', 'kind') if k in _l}, **{k: _x[k] for k in ('note', 'kind') if k in _x}})

# Two stations of one city with the same name become one station: warn when they are far apart
# (Shenyang's tram stop 综合保税区 is 14 km from the metro station). Fix with a 'rename' on one line.
import math as _m
_pos = {}
for _l in METRO:
    for s in _l['st']:
        if s.get('ll'): _pos.setdefault(f"{_l['city']}:{s['zh']}", []).append((_l['id'], s['ll']))
for _k, _v in _pos.items():
    _far = max(111 * _m.hypot(a[1][0] - b[1][0], (a[1][1] - b[1][1]) * 0.8) for a in _v for b in _v)
    if _far > 1.5: print(f'WARNING {_k}: same name, {_far:.1f} km apart on {", ".join(sorted({x[0] for x in _v}))}')
