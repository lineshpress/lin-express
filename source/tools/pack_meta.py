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

# Train services between regions (not needed for trips inside one region)
RAIL = dict(id='CNR', en='China high-speed rail', zh='全国高铁',
            note='Trains between regions, e.g. Guangzhou or Shenzhen to Wuhan.',
            lines=['GZWH', 'SZWH'])
