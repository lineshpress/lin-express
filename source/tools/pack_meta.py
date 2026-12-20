"""Region packs: which cities are downloadable instead of built in, and the per-city
settings the app needs for them (fares, hours, speeds, payment, tips, popular trips, map).

The built-in data is Guangdong + Hong Kong + Macau. Every city listed in CITIES becomes
packs/<ID>.json; RAIL lists the train services that join regions (packs/CNR.json).

fare: tiers [[up_to_km, yuan], ...]; past the last tier, 'top' yuan, plus 'step' [km, yuan]
      added for every further `km` (open-ended distance fares, e.g. Beijing).
hours: typical first and last departures, as decimal hours (24.5 = 00:30).
"""

PROVINCES = {
    'BJ': ('Beijing', '北京'),          # municipalities are their own region
    'SH': ('Shanghai', '上海'),
    'TJ': ('Tianjin', '天津'),
    'CQ': ('Chongqing', '重庆'),
    'SC': ('Sichuan', '四川'),
    'ZJ': ('Zhejiang', '浙江'),
    'JS': ('Jiangsu', '江苏'),
    'SN': ('Shaanxi', '陕西'),
    'HN': ('Hunan', '湖南'),
    'HA': ('Henan', '河南'),
    'SD': ('Shandong', '山东'),
    'HB': ('Hubei', '湖北'),
    'AH': ('Anhui', '安徽'),
    'LN': ('Liaoning', '辽宁'),
    'FJ': ('Fujian', '福建'),
    'YN': ('Yunnan', '云南'),
    'GX': ('Guangxi', '广西'),
}

CITIES = {
    'WH': dict(
        prov='HB', en='Wuhan', zh='武汉', sys='Wuhan metro', sign='地铁 Metro',
        fare=dict(tiers=[[9, 2], [14, 3], [21, 4], [30, 5], [42, 6], [56, 7], [72, 8]], top=9),
        hours=[6, 23],
        speed={'WH7': 55, 'WH11': 55, 'WH16': 70, 'WH19': 70, 'WHYL': 55, 'WH1': 40},
        ab={'WHYL': 'YL'}, zhn={'WHYL': '阳逻线'},
        pay='Search <b>武汉地铁</b> in Alipay or WeChat for the Wuhan Metro ride code (乘车码). It is separate from the Guangdong codes. '
            'Ticket machines sell single tickets, and the 武汉通 Wuhan Tong card also works.',
        tips={
            'R:武汉': 'Wuhan station (武汉站) is in the north-east of the city. Metro: Line 4 (武汉火车站) under the station, Line 19 at the west '
                     'square (武汉站西广场) and Line 5 at the east square (武汉站东广场).',
            'WH:宝通寺': "For Wushang Dream Plaza (武商梦时代): stay inside the station and follow the 武商梦时代 signs. Escalators lead "
                       "straight into the mall's B1 floor.",
        },
        pop=[['GZ:体育西路', 'WH:宝通寺', 'Guangzhou → Wuhan'], ['SZ:福田', 'WH:江汉路', 'Shenzhen → Wuhan']],
        start='WH:江汉路',
        map=None,   # e.g. dict(file='wh.jpg', note='… Map by …, Wikimedia Commons, CC BY-SA 4.0')
    ),
}

CITIES['BJ'] = dict(
    prov='BJ', en='Beijing', zh='北京', sys='Beijing Subway', source='wikidata:Q235319', bbox=[115.7, 39.4, 117.2, 40.6],
    fare=dict(tiers=[[6, 3], [12, 4], [22, 5], [32, 6]], top=7, step=[20, 1]),
    farenote={'BJSDJ': 'Capital Airport Express ¥25', 'BJDXJ': 'Daxing Airport Express ¥10–35'},
    hours=[5, 23],
    speed={'BJSDJ': 80, 'BJDXJ': 110, 'BJCP': 55, 'BJFS': 55, 'BJDX': 55, 'BJYZ': 55, 'BJ17': 65, 'BJ19': 70, 'BJ16': 50,
           'BJS1': 40, 'BJT1': 20, 'BJXJ': 20, 'BJYF': 45, 'BJ18': 55},
    ab={'BJSDJ': 'CAE', 'BJDXJ': 'DAE', 'BJCP': 'CP', 'BJFS': 'FS', 'BJDX': 'DX', 'BJYZ': 'YZ', 'BJXJ': 'XJ', 'BJYF': 'YF'},
    zhn={'BJSDJ': '首都机场线', 'BJDXJ': '大兴机场线', 'BJCP': '昌平线', 'BJFS': '房山线', 'BJDX': '大兴线', 'BJYZ': '亦庄线',
         'BJXJ': '西郊线', 'BJYF': '燕房线', 'BJS1': 'S1线', 'BJT1': '亦庄T1线'},
    pay='In Alipay or WeChat, search <b>北京地铁</b> or open the <b>亿通行</b> mini-program for the Beijing ride code (乘车码). '
        'Ticket machines sell single tickets, and the 北京一卡通 Yikatong card works too. Airport express lines have their own fares.',
    tips={'BJ:3号航站楼': 'Capital Airport Express trains run Terminal 3 → Terminal 2 → Sanyuanqiao → Dongzhimen → Beixinqiao, then back.'},
    pop=[],
    fix={'BJ1': {'drop': ['53号']}, 'BJ17': {'add': [['红军营', '望京西']]}, 'BJBT': {'skip': True}, 'BJ3': {'drop': ['甘家口']},
         'BJT1': {'kind': 'tram'}, 'BJXJ': {'kind': 'tram'}},
    map=None,
)

CITIES['SH'] = dict(
    prov='SH', en='Shanghai', zh='上海', sys='Shanghai Metro', source='wikidata:Q462201',
    fare=dict(tiers=[[6, 3]], top=4, step=[10, 1]),
    farenote={'SHCFS': 'Maglev ¥50 one way, ¥40 with a same-day air ticket'},
    hours=[5.5, 23],
    speed={'SHCFS': 200, 'SH16': 65, 'SH17': 55, 'SH11': 50, 'SH2': 42, 'SH5': 45, 'SH18': 40, 'SHPJ': 25, 'SHT1': 20, 'SHT2': 20},
    ab={'SHCFS': 'MAG', 'SHPJ': 'PJ', 'SHT1': 'T1', 'SHT2': 'T2'},
    zhn={'SHCFS': '磁浮线', 'SHPJ': '浦江线', 'SH5B': '5号线支线', 'SH10B': '10号线支线', 'SH11B': '11号线支线', 'SHT1': '松江有轨电车T1', 'SHT2': '松江有轨电车T2'},
    pay='In Alipay or WeChat, search <b>上海地铁</b> (or use the Metro大都会 app) for the Shanghai ride code (乘车码). '
        'Ticket machines sell single tickets, the 上海公共交通卡 card works, and gates marked with a card logo take contactless bank cards. '
        'The Maglev sells its own tickets at its stations.',
    tips={
        'SH:浦东1号2号航站楼': 'Pudong Airport: Line 2 is slow to the city (about 1 hour 15 minutes to People’s Square). The Maglev runs to '
                            'Longyang Road in about 8 minutes, then change to Lines 2, 7, 16 or 18.',
        'SH:虹桥火车站': 'Hongqiao railway station and Hongqiao Airport Terminal 2 are next to each other, one stop apart on Lines 2 and 10.',
    },
    pop=[['SH:人民广场', 'SH:迪士尼', 'People’s Square → Disneyland'], ['SH:虹桥火车站', 'SH:南京东路', 'Hongqiao station → the Bund']],
    fix={'SH11': {'rename': {'陈翔路': ['陈翔公路', 'Chenxiang Highway']}, 'seq': ['嘉定北', '嘉定西', '白银路', '嘉定新城', '马陆', '陈翔路', '南翔', '桃浦新村', '武威路', '祁连山路', '李子园',
                          '上海西站', '真如', '枫桥路', '曹杨路', '隆德路', '江苏路', '交通大学', '徐家汇', '上海游泳馆', '龙华', '云锦路',
                          '龙耀路', '东方体育中心', '三林', '三林东', '浦三路', '康恒路', '御桥', '罗山路', '秀沿路', '康新公路', '迪士尼']},
         '+': {'SH11B': dict(name='Line 11 (branch to Huaqiao)', **{'from': 'SH11'}, seq=[
             '花桥', '光明路', '兆丰路', '安亭', '上海汽车城', '昌吉东路',
             {'zh': '上海赛车场', 'en': 'Shanghai Circuit', 'll': [31.33385, 121.22166]}, '嘉定新城'])}},
    map=None,
)

CITIES['CQ'] = dict(
    prov='CQ', en='Chongqing', zh='重庆', sys='Chongqing Rail Transit', source='wikidata:Q1190894',
    fare=dict(tiers=[[6, 2], [11, 3], [17, 4], [24, 5], [32, 6], [41, 7], [51, 8], [63, 9], [75, 10]], top=11, step=[15, 1]),
    hours=[6.5, 22.5],
    speed={'CQ2': 30, 'CQ3': 34, 'CQ4': 50, 'CQ6': 45, 'CQ10': 50, 'CQ15': 55, 'CQSJT': 65, 'CQSJTB': 60, 'CQGB': 45, 'CQ18': 45},
    ab={'CQH': 'L', 'CQSJT': 'BT', 'CQSJTB': 'JT', 'CQGB': '6G'},
    zhn={'CQH': '环线', 'CQSJT': '璧铜线', 'CQSJTB': '江跳线', 'CQGB': '国博线', 'CQ6B': '6号线支线', 'CQ3B': '3号线空港支线'},
    pay='In Alipay or WeChat, search <b>重庆轨道交通</b> (or use the 渝畅行 app) for the Chongqing ride code (乘车码). '
        'Ticket machines sell single tickets, and the 重庆畅通卡 transport card works too.',
    tips={'CQ:李子坝': 'Line 2 runs through a residential building here. The free viewing platform is at street level below the station: '
                      'leave by the exit for 李子坝观景平台.'},
    pop=[['CQ:江北机场T3航站楼', 'CQ:小什字', 'Airport → Hongyadong'], ['CQ:重庆北站南广场', 'CQ:李子坝', 'Chongqing North → Liziba']],
    fix={'CQ3': {'note': 'Monorail.', 'seq': ['鱼洞', '金竹', '鱼胡路', '学堂湾', '大山村', '花溪', '岔路口', '九公里', '麒龙', '八公里', '重庆交通大学', '六公里',
                         '重庆工商大学', '四公里', '南坪', '工贸', '铜元局', '两路口', '牛角沱', '华新街', '观音桥', '红旗河沟', '嘉州路',
                         '郑家院子', '唐家院子', '狮子坪', '重庆北站南广场', '龙头寺', '童家院子', '金渝', '金童路', '鸳鸯', '园博园', '翠云',
                         '长福路', '回兴', '双龙', '碧津', '江北机场T2航站楼']},
         '+': {'CQ3B': dict(name='Line 3 airport branch', **{'from': 'CQ3'}, seq=['碧津', '双凤桥', '空港广场', '高堡湖', '观月路', '莲花', '举人坝'])},
         'CQ10': {'drop': ['南坪']},   # OpenStreetMap's Line 10 has no stop here (built but not opened?); Wikidata lists one
         'CQ9': {'drop': ['嘉华轨道专用桥']}, 'CQ15': {'drop': ['双碑', '陈家桥', '大学城']}, 'CQ18': {'drop': ['小什字', '七星岗']},
         'CQZKC': {'skip': True}, 'CQ10B': {'skip': True},
         'CQ2': {'note': 'Monorail. Between 牛角沱 and 佛图关 the train passes through a residential building at 李子坝.'},
         'CQ3B': {'note': 'Monorail. Change at 碧津 for the main line and the airport.'},
         'CQGB': {'name': 'Line 6 Expo branch'}},
    map=None,
)

CITIES['TJ'] = dict(
    prov='TJ', en='Tianjin', zh='天津', sys='Tianjin Metro', source='wikidata:Q515817',
    fare=dict(tiers=[[5, 2], [10, 3], [16, 4], [23, 5], [31, 6], [40, 7], [50, 8]], top=9, step=[20, 1]),
    hours=[6, 22.5],
    speed={'TJ9': 55, 'TJZ4': 55, 'TJJJ': 60, 'TJ2': 38, 'TJ4': 38, 'TJ4N': 40},
    ab={'TJZ4': 'Z4', 'TJJJ': 'JJ'},
    zhn={'TJZ4': 'Z4线', 'TJJJ': '津静线', 'TJ4N': '4号线北段'},
    pay='In Alipay or WeChat, search <b>天津地铁</b> (or use the 天津地铁 app) for the Tianjin ride code (乘车码). '
        'Ticket machines sell single tickets, and the 天津城市一卡通 card works too.',
    tips={'TJ:天津站': 'Tianjin station: Lines 2, 3 and 9. The Italian Style Town is about 10 minutes’ walk; '
                     'Jinwan Plaza (津湾广场, Line 3) is across the Hai River.'},
    pop=[['TJ:天津站', 'TJ:建国道意风区', 'Tianjin station → Italian Style Town'], ['TJ:滨海国际机场', 'TJ:营口道', 'Airport → Five Great Avenues']],
    fix={'TJ1': {'drop': ['新华路']}, 'TJ7': {'drop': ['中山路', '外院附中']}, 'TJ1B': {'skip': True},
         'TJ4': {'seq': ['新兴村', '民航大学', '航双路', '跃进北路', '登州南路', '沙柳南路', '万东路', '泰昌路', '成林道', '六纬路', '徐州道',
                         '和平路', '金街', '东南角']},
         'TJ10': {'seq': [{"zh": "于台", "en": "Yutai", "ll": [39.0455, 117.15621]}, {"zh": "瑶环路", "en": "Yaohuanlu", "ll": [39.05367, 117.16859]}, "昌凌路", "丽江道", {"zh": "江湾二支路", "en": "Jiangwanerzhilu", "ll": [39.06283, 117.19953]}, {"zh": "友谊南路", "en": "Youyinanlu", "ll": [39.06282, 117.21114]}, "南珠桥", {"zh": "春海路", "en": "Chunhailu", "ll": [39.06209, 117.23686]}, {"zh": "玛钢厂", "en": "Magangchang", "ll": [39.06153, 117.24611]}, {"zh": "微山路", "en": "Weishanlu", "ll": [39.06196, 117.25384]}, "财经大学", {"zh": "柳林路", "en": "Liulinlu", "ll": [39.07142, 117.27859]}, "环宇道", {"zh": "龙涵道", "en": "Longhandao", "ll": [39.09341, 117.28097]}, {"zh": "金贸产业园", "en": "Jinmaochanyeyuan", "ll": [39.10182, 117.28138]}, {"zh": "方山道", "en": "Fangshandao", "ll": [39.10911, 117.28318]}, "沙柳南路", {"zh": "万山道", "en": "Wanshandao", "ll": [39.12378, 117.28133]}, {"zh": "香山道", "en": "Xiangshandao", "ll": [39.13091, 117.28007]}, {"zh": "崂山道", "en": "Laoshandao", "ll": [39.1376, 117.27741]}, "屿东城"]},
         '+': {'TJ4N': dict(name='Line 4 (north section)', **{'from': 'TJ4'}, seq=[
             '西站', '同城商务区西于庄', '西沽公园', '北洋桥', '白庙', '柳滩', '天穆', '南仓', '果园南道', '北仓', '延吉道', '西赵庄', '双街', '柴楼', '郎园', '小街'])}},
    map=None,
)

CITIES['CD'] = dict(
    prov='SC', en='Chengdu', zh='成都', sys='Chengdu Metro', source='wikidata:Q1660063',
    fare=dict(tiers=[[4, 2], [8, 3], [12, 4], [18, 5], [24, 6], [32, 7], [40, 8], [50, 9]], top=10, step=[20, 1]),
    farenote={'CD18': 'Line 18 has its own, higher fares'},
    hours=[6, 23],
    speed={'CD18': 85, 'CDS3': 80, 'CD19': 70, 'CD17': 60, 'CDR2': 20, 'CDR2B': 20},
    ab={'CDS3': 'S3', 'CDR2': 'R2', 'CDR2B': 'R2'},
    zhn={'CDS3': '资阳线', 'CD1B': '1号线支线', 'CDR2': '蓉2号线', 'CDR2B': '蓉2号线支线'},
    pay='In Alipay or WeChat, search <b>成都地铁</b> (or use the 天府通 app) for the Chengdu ride code (乘车码). '
        'Ticket machines sell single tickets, and the 天府通 card works too.',
    tips={'CD:天府机场1号2号航站楼': 'Tianfu Airport: Line 18 to the city. Some Line 18 trains are expresses that run non-stop to '
                                '火车南站 (Chengdu South), about 35 minutes.'},
    pop=[['CD:春熙路', 'CD:熊猫大道', 'Chunxi Road → Panda Base'], ['CD:天府机场1号2号航站楼', 'CD:春熙路', 'Tianfu Airport → Chunxi Road']],
    fix={'CD18': {'drop': ['倪家桥']},   # the northern extension isn't open: OSM's Line 18 starts at 火车南站
         'CD30': {'drop': ['石羊']}},     # no links on Line 30: a future interchange
    map=None,
)

CITIES['HGH'] = dict(
    prov='ZJ', en='Hangzhou', zh='杭州', sys='Hangzhou Metro', source='osm',
    fare=dict(tiers=[[4, 2], [8, 3], [12, 4], [18, 5], [24, 6]], top=7, step=[8, 1]),
    farenote={'HGHHHCJ': 'the Hanghai line to Haining has its own fares'},
    hours=[6, 23],
    speed={'HGH19': 75, 'HGH16': 65, 'HGHHHCJ': 65, 'HGH7': 50, 'HGH8': 50},
    ab={'HGHHHCJ': 'HH'}, zhn={'HGHHHCJ': '杭海城际', 'HGH3B': '3号线支线', 'HGH6B': '6号线支线'},
    pay='Hangzhou is Alipay’s home town: in Alipay (or WeChat) search <b>杭州地铁</b> for the Hangzhou ride code (乘车码). '
        'Ticket machines sell single tickets, and the 杭州通 card works too.',
    tips={'HGH:萧山国际机场': 'Xiaoshan Airport: Line 19 is the fast airport line, to Hangzhou East (火车东站, about 25 min) and '
                          'Hangzhou West. Lines 1 and 7 also stop here, more slowly.',
          'HGH:龙翔桥': 'For West Lake (西湖): take exit B or C and walk west for 5 minutes to the lakeside.'},
    pop=[['HGH:火车东站', 'HGH:龙翔桥', 'Hangzhou East → West Lake'], ['HGH:萧山国际机场', 'HGH:武林广场', 'Airport → Wulin Square']],
    fix={'HGHHHCJ': {'name': 'Hanghai Intercity'}},
    map=None,
)

CITIES['NJ'] = dict(
    prov='JS', en='Nanjing', zh='南京', sys='Nanjing Metro', source='osm',
    fare=dict(tiers=[[10, 2], [16, 3], [22, 4], [30, 5], [38, 6], [48, 7], [58, 8], [70, 9]], top=10, step=[14, 1]),
    hours=[6, 23],
    speed={'NJS1': 75, 'NJS2': 70, 'NJS3': 65, 'NJS6': 70, 'NJS7': 70, 'NJS8': 70, 'NJNCX': 75},
    ab={'NJNCX': 'NC'}, zhn={'NJNCX': '宁滁线', 'NJS2': 'S2号线'},
    pay='In Alipay or WeChat search <b>南京地铁</b> (or use the 与宁同行 app) for the Nanjing ride code (乘车码). Ticket machines sell single tickets, and the 金陵通 card works too.',
    tips={'NJ:南京南站': 'Nanjing South (high-speed trains): Lines 1, 3, S1 and S3. Line S1 goes to Lukou Airport in about 35 minutes.',
          'NJ:禄口机场': 'Lukou Airport: Line S1 to Nanjing South (南京南站), then Line 1 or 3 into the city.'},
    pop=[['NJ:南京南站', 'NJ:夫子庙', 'Nanjing South → Confucius Temple'], ['NJ:新街口', 'NJ:苜蓿园', 'Xinjiekou → Sun Yat-sen Mausoleum']],
    fix={'NJTHX': {'skip': True}, 'NJTQL': {'skip': True},   # the Hexi and Qilin trams: OSM has only a few of their stops
         'NJNCX': {'skip': True},   # the Ningchu line's Nanjing end isn't open: today it runs only inside Chuzhou
         'NJS2': {'name': 'Line S2 (to Ma\'anshan)'}},
    map=None,
)

CITIES['SUZ'] = dict(
    prov='JS', en='Suzhou', zh='苏州', sys='Suzhou Rail Transit', source='osm',
    fare=dict(tiers=[[6, 2], [11, 3], [17, 4], [24, 5], [32, 6], [41, 7], [51, 8]], top=9, step=[10, 1]),
    hours=[6, 23],
    speed={'SUZ11': 50},
    pay='In Alipay or WeChat search <b>苏州地铁</b> (or use the 苏e行 app) for the Suzhou ride code (乘车码). Ticket machines sell single tickets, and the 苏州通 card works too.',
    tips={'SUZ:花桥': 'Huaqiao is shared with Shanghai Line 11: change here for Shanghai (Anting, Jiading, the city centre). Shanghai uses its own ride code.',
          'SUZ:苏州火车站': 'Suzhou station: Lines 2 and 4. For the old town take Line 4 south to 乐桥, or walk 15 minutes.'},
    pop=[['SUZ:苏州火车站', 'SUZ:拙政园苏博', 'Suzhou station → Humble Administrator’s Garden'], ['SUZ:东方之门', 'SUZ:山塘街', 'Gate of the Orient → Shantang Street']],
    fix={'SUZ11': {'note': 'Line 11 runs from Hengshan (横山) over Line 3’s tracks to Kunshan and Huaqiao (花桥), where it meets Shanghai Line 11.'}},
    map=None,
)

CITIES['XA'] = dict(
    prov='SN', en='Xi\'an', zh='西安', sys='Xi\'an Metro', source='osm',
    fare=dict(tiers=[[6, 2], [11, 3], [16, 4], [23, 5], [30, 6]], top=7, step=[9, 1]),
    hours=[6, 23.5],
    speed={'XA14': 60, 'XA16': 55, 'XAXAGX': 32, 'XATCLYG': 20},
    ab={'XAXAGX': 'YB', 'XATCLYG': 'ART'}, zhn={'XAXAGX': '高新云巴', 'XATCLYG': '昆明池智轨'},
    pay='In Alipay or WeChat search <b>西安地铁</b> for the Xi\'an ride code (乘车码). Ticket machines sell single tickets, and the 长安通 card works too.',
    tips={'XA:西安北站': 'Xi\'an North (high-speed trains): Lines 2, 4 and 14. Line 14 goes to Xianyang Airport in about 30 minutes.',
          'XA:秦陵西': 'For the Terracotta Army: the museum is about 2 km from the station. Take a shuttle bus or taxi from outside.'},
    pop=[['XA:西安北站', 'XA:钟楼', 'Xi\'an North → Bell Tower'], ['XA:钟楼', 'XA:大雁塔', 'Bell Tower → Big Wild Goose Pagoda']],
    fix={'XAXAGX': {'name': 'Gaoxin Sky Shuttle', 'kind': 'tram', 'note': 'Small driverless suspended cars (云巴).'},
         'XATCLYG': {'name': 'Kunming Lake ART', 'kind': 'tram', 'note': 'Trackless tram (智轨) for visitors around Kunming Lake.'}},
    map=None,
)

CITIES['CS'] = dict(
    prov='HN', en='Changsha', zh='长沙', sys='Changsha Metro', source='osm',
    fare=dict(tiers=[[4, 2], [8, 3], [12, 4], [18, 5], [24, 6]], top=7, step=[8, 1]),
    farenote={'CSCFJC': 'Maglev ¥20 one way'},
    hours=[6.5, 23],
    speed={'CSCFJC': 100, 'CSY1': 25, 'CS6': 50},
    ab={'CSCFJC': 'Mag', 'CSY1': 'Y1'}, zhn={'CSCFJC': '磁浮快线', 'CSY1': '大王山云巴'},
    pay='In Alipay or WeChat search <b>长沙地铁</b> for the Changsha ride code (乘车码). Ticket machines sell single tickets, and the 长沙通 card works too. The Maglev takes the same code.',
    tips={'CS:长沙火车南站': 'Changsha South (high-speed trains): Lines 2 and 4, and the Maglev to the airport (8 minutes, ¥20).',
          'CS:黄花机场T1T2': 'Huanghua Airport: the Maglev to Changsha South is fastest; Line 6 goes straight into the city centre.'},
    pop=[['CS:长沙火车南站', 'CS:五一广场', 'Changsha South → Wuyi Square'], ['CS:黄花机场T1T2', 'CS:橘子洲', 'Airport → Orange Isle']],
    fix={'CSCFJC': {'name': 'Maglev Express', 'rename': {'磁浮高铁站': ['长沙火车南站', 'Changsha South Railway Station'],
                                                     '磁浮机场': ['黄花机场T1T2', 'Huanghua Airport T1 & T2'], '磁浮㮾梨': ['㮾梨', 'Langli']}},
         'CSY1': {'name': 'Dawangshan Sky Shuttle', 'kind': 'tram', 'note': 'Small driverless suspended cars (云巴).'}},
    map=None,
)

CITIES['ZZ'] = dict(
    prov='HA', en='Zhengzhou', zh='郑州', sys='Zhengzhou Metro', source='osm',
    fare=dict(tiers=[[6, 2], [11, 3], [16, 4], [23, 5], [30, 6]], top=7, step=[9, 1]),
    hours=[6, 23],
    speed={'ZZ9': 60, 'ZZZXX': 75, 'ZZ8': 50},
    ab={'ZZZXX': 'ZX'}, zhn={'ZZ9': '城郊线', 'ZZZXX': '郑许线'},
    pay='In Alipay or WeChat search <b>郑州地铁</b> (or use the 商易行 app) for the Zhengzhou ride code (乘车码). Ticket machines sell single tickets, and the 绿城通 card works too.',
    tips={'ZZ:郑州东站': 'Zhengzhou East (high-speed trains): Lines 1, 5 and 8.',
          'ZZ:新郑机场': 'Xinzheng Airport: Line 9 (城郊线) north to the city, changing at 南四环 for Line 2; the Zhengxu line runs south to Xuchang.'},
    pop=[['ZZ:郑州东站', 'ZZ:二七广场', 'Zhengzhou East → Erqi Square'], ['ZZ:新郑机场', 'ZZ:郑州火车站', 'Airport → Zhengzhou station']],
    fix={'ZZ5': {'color': '#4ba946'}, 'ZZZXX': {'name': 'Zhengxu Line (to Xuchang)'}, 'en': {'新郑机场': 'Xinzheng Airport'}},
    map=None,
)

CITIES['QD'] = dict(
    prov='SD', en='Qingdao', zh='青岛', sys='Qingdao Metro', source='osm',
    fare=dict(tiers=[[6, 2], [11, 3], [16, 4], [23, 5], [30, 6]], top=7, step=[9, 1]),
    hours=[6, 22.5],
    speed={'QD8': 75, 'QDLGKX': 75, 'QDXHAK': 75, 'QDTR1': 20},
    ab={'QDLGKX': '11', 'QDXHAK': '13', 'QDTR1': 'T'}, zhn={'QDLGKX': '11号线', 'QDXHAK': '13号线', 'QDTR1': '有轨电车'},
    pay='In Alipay or WeChat search <b>青岛地铁</b> (or use the 青岛地铁 app) for the Qingdao ride code (乘车码). Ticket machines sell single tickets, and the 琴岛通 card works too.',
    tips={'QD:胶东机场': 'Jiaodong Airport: Line 8 to Qingdao North (青岛北站, about 30 minutes), then Line 1 or 3 into the city.',
          'QD:青岛站': 'Qingdao station is in the old town: Zhanqiao Pier and the seafront are a 5-minute walk south.'},
    pop=[['QD:青岛站', 'QD:五四广场', 'Qingdao station → May Fourth Square'], ['QD:胶东机场', 'QD:青岛站', 'Airport → Qingdao station']],
    fix={'QDLGKX': {'name': 'Line 11 (Blue Valley)'}, 'QDXHAK': {'name': 'Line 13 (West Coast)'},
         'QDTR1': {'name': 'Chengyang Tram'}, 'en': {'胶东机场': 'Jiaodong Airport'}},
    map=None,
)

CITIES['WX'] = dict(
    prov='JS', en='Wuxi', zh='无锡', sys='Wuxi Metro', source='wikidata',
    fare={'tiers': [[6, 2], [11, 3], [17, 4], [24, 5], [32, 6]], 'top': 7, 'step': [9, 1]}, hours=[6, 22.5],
    speed={'WXS1': 80}, ab={'WXS1': 'S1'}, zhn={'WXS1': 'S1线'},
    pay='In Alipay or WeChat search <b>无锡地铁</b> for the Wuxi ride code (乘车码). Ticket machines sell single tickets, and the 无锡太湖卡 card works too.',
    tips={'WX:无锡东站': 'Wuxi East (high-speed trains to Shanghai and Nanjing): Line 2.',
          'WX:硕放机场': 'Sunan Shuofang Airport: Line 3 to Wuxi station (无锡火车站) in about 40 minutes.'},
    pop=[['WX:无锡火车站', 'WX:南禅寺', 'Wuxi station → Nanchan Temple'], ['WX:无锡东站', 'WX:三阳广场', 'Wuxi East → Sanyang Square']],
    fix={'WX4': {'drop': ['锡士路', '无锡新区', '新安', '交响音乐厅', '华庄', '瑞景道']},   # not on OSM's Line 4, which ends at 博览中心
         'names': {'无锡东': ['无锡东站', 'Wuxi East Railway Station']}},
    map=None,
)

CITIES['NB'] = dict(
    prov='ZJ', en='Ningbo', zh='宁波', sys='Ningbo Rail Transit', source='wikidata',
    fare={'tiers': [[4, 2], [8, 3], [12, 4], [18, 5], [24, 6]], 'top': 7, 'step': [8, 1]}, hours=[6, 23],
    speed={'NB12': 90},
    pay='In Alipay or WeChat search <b>宁波地铁</b> for the Ningbo ride code (乘车码). Ticket machines sell single tickets.',
    tips={'NB:宁波火车站': 'Ningbo station (high-speed trains): Lines 2 and 4.',
          'NB:栎社国际机场': 'Lishe Airport: Line 2 to Ningbo station (宁波火车站) in about 20 minutes.'},
    pop=[['NB:宁波火车站', 'NB:外滩大桥', 'Ningbo station → Old Bund'], ['NB:栎社国际机场', 'NB:鼓楼', 'Airport → Gulou']],
    fix={'NB5': {'drop': ['云飞路', '榭嘉']}},   # no links on Line 5 and not on OSM's Line 5
    map=None,
)

CITIES['HF'] = dict(
    prov='AH', en='Hefei', zh='合肥', sys='Hefei Metro', source='wikidata',
    fare={'tiers': [[6, 2], [11, 3], [17, 4], [24, 5], [32, 6]], 'top': 7, 'step': [9, 1]}, hours=[6, 23],
    speed={'HFS1': 80}, ab={'HFS1': 'S1'}, zhn={'HFS1': 'S1线'},
    pay='In Alipay or WeChat search <b>合肥轨道</b> for the Hefei ride code (乘车码). Ticket machines sell single tickets.',
    tips={'HF:合肥南站': 'Hefei South (high-speed trains): Lines 1, 4 and 5.',
          'HF:新桥2号航站楼': 'Xinqiao Airport: Line S1 to Hefei West station (合肥西站) and the city.'},
    pop=[['HF:合肥南站', 'HF:包公园', 'Hefei South → Baogong Park'], ['HF:合肥火车站', 'HF:三孝口', 'Hefei station → Sanxiaokou']],
    fix={'HF7': {'seq': [{'zh': '徽富路', 'en': 'Huifu Road', 'll': [31.742689, 117.318672]}, '嵩山路', '紫庐', {'zh': '广西路', 'en': 'Guangxi Road', 'll': [31.742691, 117.285866]}, '要素大市场', {'zh': '习友路', 'en': 'Xiyou Road', 'll': [31.757969, 117.264786]}, {'zh': '清潭路', 'en': 'Qingtan Road', 'll': [31.755411, 117.254227]}, {'zh': '耕耘路', 'en': 'Gengyun Road', 'll': [31.761831, 117.244736]}, {'zh': '石门路', 'en': 'Shimen Road', 'll': [31.772827, 117.244827]}, '天都路', {'zh': '莲花路', 'en': 'Lianhua Road', 'll': [31.77833, 117.225861]}, '徽园', '繁华大道', '翡翠公园']},   # Wikidata mixes in another alignment: the stations follow OSM's Line 7
         'HF6': {'seq': ['青龙岗', '合肥七中', '量子科学中心', '科大先研院', '北雁湖', '开福寺', '梦城', '松荫桥', '洪岗', '陆军兵种大学', '南七里', '市第三医院', '卫岗', '朱岗', '尧渡河路', '市儿童医院', {'zh': '市博物馆', 'en': 'Hefei Museum', 'll': [31.831986, 117.361588]}, '钢红', '大兴集', '伏龙', '龙塘']},
         'HF8': {'drop': ['四牌楼', '望湖城西', '南站南广场', '清水冲', '九联圩']},   # future extension: no links on Line 8
         'names': {'丙子埠': ['丙子铺', 'Bingzipu'], '省行政中心东': ['省政务中心东', 'Provincial Government Center East']}},
    map=None,
)

CITIES['JN'] = dict(
    prov='SD', en='Jinan', zh='济南', sys='Jinan Metro', source='wikidata',
    fare=dict(tiers=[[6, 2], [12, 3], [19, 4], [27, 5], [36, 6]], top=7, step=[10, 1]), hours=[6, 22.5],
    speed={'JNJY': 75, 'JN1': 55}, ab={'JNJY': 'JY'}, zhn={'JNJY': '济阳线'},
    pay='In Alipay or WeChat search <b>济南地铁</b> for the Jinan ride code (乘车码). Ticket machines sell single tickets.',
    tips={'JN:济南西站': 'Jinan West (high-speed trains from Beijing and Shanghai): Line 1. Jinan’s old centre (Quancheng Square, Baotu Spring) has no metro yet: take a taxi or bus.',
          'JN:济南东站': 'Jinan East (high-speed trains): Lines 3 and 6 and the Jiyang line.'},
    pop=[['JN:济南西站', 'JN:千佛山', 'Jinan West → Thousand Buddha Mountain'], ['JN:机场南', 'JN:济南东站', 'Airport → Jinan East']],
    fix={'names': {'茂陵山': ['茂岭山', 'Maolingshan'], '凤凰路': ['凤凰北路', 'Fenghuang North Road'], '春风悦动公园': ['春风跃动公园', 'Chunfeng Yuedong Park']}},
    map=None,
)

CITIES['SY'] = dict(
    prov='LN', en='Shenyang', zh='沈阳', sys='Shenyang Metro', source='wikidata',
    fare=dict(tiers=[[9, 2], [15, 3], [22, 4], [30, 5]], top=6, step=[10, 1]), hours=[5.5, 22.5],
    speed={'SYT5': 20}, ab={'SYT5': 'T5'}, zhn={'SYT5': '有轨电车5号线'},
    pay='In Alipay or WeChat search <b>沈阳地铁</b> for the Shenyang ride code (乘车码). Ticket machines sell single tickets, and the 盛京通 card works too.',
    tips={'SY:沈阳北站': 'Shenyang North (most high-speed trains): Lines 2 and 4.',
          'SY:桃仙机场': 'Taoxian Airport: Line 2 north to the city centre (青年大街, about 45 minutes).'},
    pop=[['SY:沈阳北站', 'SY:中街', 'Shenyang North → Zhongjie'], ['SY:桃仙机场', 'SY:青年大街', 'Airport → Qingnian Avenue']],
    fix={'SYT5': {'rename': {'综合保税区': ['浑南综合保税区', 'Hunnan Bonded Zone']}, 'name': 'Tram 5', 'note': 'Hunnan tram: Olympic Center to Shenfu New City. Shenyang’s other tram lines are not included yet.'}},
    map=None,
)

CITIES['FZ'] = dict(
    prov='FJ', en='Fuzhou', zh='福州', sys='Fuzhou Metro', source='wikidata',
    fare={'tiers': [[6, 2], [11, 3], [17, 4], [24, 5], [32, 6]], 'top': 7, 'step': [9, 1]}, farenote={'FZBHK': 'the Binhai Express has its own fares'}, hours=[6.5, 23],
    speed={'FZBHK': 80}, ab={'FZBHK': 'BH'}, zhn={'FZBHK': '滨海快线'},
    pay='In Alipay or WeChat search <b>福州地铁</b> for the Fuzhou ride code (乘车码). Ticket machines sell single tickets.',
    tips={'FZ:福州火车南站': 'Fuzhou South (most high-speed trains): Lines 1 and 5.',
          'FZ:机场': 'Changle Airport: the Binhai Express to Fuzhou station (福州火车站) via the city centre.'},
    pop=[['FZ:福州火车南站', 'FZ:东街口', 'Fuzhou South → Dongjiekou'], ['FZ:机场', 'FZ:福州火车站', 'Airport → Fuzhou station']],
    fix={'FZ6': {'seq': ['十八孔闸', {'zh': '金滨路', 'en': 'Jinbin Road', 'll': [25.874387, 119.600148]}, '沙尾', '滨海中央商务区', {'zh': '万沙·滨海三中', 'en': 'Wansha', 'll': [25.898266, 119.606178]}, '万寿', '下吴', '沙京', '鹤上', '吴航', '十洋', '郑和', '航城', '营前', '下洋', '梁厝', '樟岚', '林浦', '潘墩']}, 'FZBHK': {'name': 'Binhai Express (airport)'}},
    map=None,
)

CITIES['XM'] = dict(
    prov='FJ', en='Xiamen', zh='厦门', sys='Xiamen Metro', source='wikidata',
    fare={'tiers': [[6, 2], [11, 3], [17, 4], [24, 5], [32, 6]], 'top': 7, 'step': [9, 1]}, hours=[6.5, 22.5],
    pay='In Alipay or WeChat search <b>厦门地铁</b> for the Xiamen ride code (乘车码). Ticket machines sell single tickets.',
    tips={'XM:厦门北站': 'Xiamen North (most high-speed trains): Lines 1 and 4.',
          'XM:镇海路': 'Zhongshan Road pedestrian street is a few minutes’ walk. For Gulangyu, walk on to the Dongdu or Xiamen ferry terminals (about 2 km).'},
    pop=[['XM:厦门北站', 'XM:镇海路', 'Xiamen North → Zhongshan Road'], ['XM:厦门火车站', 'XM:五缘湾', 'Xiamen station → Wuyuan Bay']],
    map=None,
)

CITIES['KM'] = dict(
    prov='YN', en='Kunming', zh='昆明', sys='Kunming Metro', source='wikidata',
    fare={'tiers': [[4, 2], [8, 3], [12, 4], [18, 5], [24, 6]], 'top': 7, 'step': [8, 1]}, hours=[6.5, 22.5],
    speed={'KM6': 60}, zhn={'KM1B': '1号线支线'},
    pay='In Alipay or WeChat search <b>昆明地铁</b> for the Kunming ride code (乘车码). Ticket machines sell single tickets.',
    tips={'KM:机场中心': 'Changshui Airport: Line 6 to 塘子巷 (Tangzixiang) in the city, about 45 minutes; change there for Line 2.',
          'KM:昆明南火车站': 'Kunming South (high-speed trains): Lines 1 and 4.'},
    pop=[['KM:机场中心', 'KM:东风广场', 'Airport → Dongfeng Square'], ['KM:昆明南火车站', 'KM:五一路', 'Kunming South → city centre']],
    fix={'KM2': {'drop': ['昆明火车站', '宝丰']}},   # Line 2 ends at 环城南路 on OSM: the extension isn't open
    map=None,
)

CITIES['DL'] = dict(
    prov='LN', en='Dalian', zh='大连', sys='Dalian Metro', source='wikidata',
    fare={'tiers': [[6, 2], [11, 3], [17, 4], [24, 5], [32, 6]], 'top': 7, 'step': [9, 1]}, hours=[6, 22],
    speed={'DL3': 60, 'DL3B': 60, 'DL12': 70, 'DL13': 70}, zhn={'DL3B': '3号线支线'},
    pay='In Alipay or WeChat search <b>大连地铁</b> for the Dalian ride code (乘车码). Ticket machines sell single tickets, and the 明珠卡 card works too.',
    tips={'DL:大连北站': 'Dalian North (high-speed trains): Lines 1 and 2.',
          'DL:机场': 'Zhoushuizi Airport: Line 2 to the city centre (中山广场) in about 30 minutes.'},
    pop=[['DL:大连北站', 'DL:中山广场', 'Dalian North → Zhongshan Square'], ['DL:中山广场', 'DL:星海广场', 'Zhongshan Square → Xinghai Square']],
    fix={'names': {'凌水': ['海事大学', 'Maritime University'], '南松路': ['虹锦路', 'Hongjin Road']}},
    map=None,
)

CITIES['NN'] = dict(
    prov='GX', en='Nanning', zh='南宁', sys='Nanning Rail Transit', source='wikidata',
    fare=dict(tiers=[[6, 2], [11, 3], [17, 4], [24, 5]], top=6, step=[8, 1]), hours=[6.5, 23],
    pay='In Alipay or WeChat search <b>南宁轨道交通</b> for the Nanning ride code (乘车码). Ticket machines sell single tickets.',
    tips={'NN:火车东站': 'Nanning East (high-speed trains): Line 1 into the city (朝阳广场 about 20 minutes).'},
    pop=[['NN:火车东站', 'NN:朝阳广场', 'Nanning East → Chaoyang Square'], ['NN:朝阳广场', 'NN:青秀山', 'Chaoyang Square → Qingxiu Mountain']],
    fix={'NN3': {'add': [['广西规划馆', {'zh': '总部基地', 'en': 'Headquarters Base', 'll': [22.769968, 108.372322]}]]}, 'NN4': {'add': [['玉象路', {'zh': '总部基地', 'en': 'Headquarters Base', 'll': [22.769968, 108.372322]}]]}},   # an interchange Wikidata lacks
    map=None,
)

# Train services between regions (not needed for trips inside one region)
RAIL = dict(id='CNR', en='China high-speed rail', zh='全国高铁',
            note='Trains between regions, e.g. Guangzhou or Shenzhen to Wuhan.',
            lines=['GZWH', 'SZWH'])
