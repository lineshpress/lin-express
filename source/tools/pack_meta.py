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
    'HL': ('Heilongjiang', '黑龙江'),
    'JL': ('Jilin', '吉林'),
    'GZH': ('Guizhou', '贵州'),
    'JX': ('Jiangxi', '江西'),
    'HE': ('Hebei', '河北'),
    'SXI': ('Shanxi', '山西'),
    'GS': ('Gansu', '甘肃'),
    'XJ': ('Xinjiang', '新疆'),
    'NM': ('Inner Mongolia', '内蒙古'),
    'HI': ('Hainan', '海南'),
}

CITIES = {
    'WH': dict(
        prov='HB', en='Wuhan', zh='武汉', sys='Wuhan metro', sign='地铁 Metro',
        fare=dict(tiers=[[9, 2], [14, 3], [21, 4], [30, 5], [42, 6], [56, 7], [72, 8]], top=9),
        hours=[6, 23],
        speed={'WH7': 55, 'WH11': 55, 'WH16': 70, 'WH19': 70, 'WHYL': 55, 'WH1': 40, 'WHL1': 22, 'WHL2': 24, 'WHL3': 22, 'WHCDT1': 24, 'WHKG': 30},
        ab={'WHYL': 'YL', 'WHL1': 'L1', 'WHL2': 'L2', 'WHL3': 'L3', 'WHCDT1': 'CD1', 'WHKG': 'KG'},
        zhn={'WHYL': '阳逻线', 'WHL1': '光谷有轨电车L1', 'WHL2': '光谷有轨电车L2', 'WHL3': '光谷有轨电车L3', 'WHCDT1': '车都T1线', 'WHKG': '光谷空轨'},
        fix={'WHL3': {'seq': ['华中大', '步行街省中医院', '常青藤路', '创业街', '雄楚大道', '新竹路', '武汉职院', '光谷天地', '软件园路', '华夏学院',
                              '万科城市花园', '武大园', '华中科技园', '三园路', '城铁汤逊湖'],    # through service over L1 and L2 tracks
                      'note': 'Through service: Huazhong University to Tangxunhu over the L1 and L2 tracks.'},
             # tram stops 2 to 5 km from the metro station of the same name
             **{l: {'rename': {'光谷大道': ['光谷大道（有轨电车）', 'Guanggu Avenue (tram)'], '光谷四路': ['光谷四路（有轨电车）', 'Guanggu 4th Road (tram)'],
                               '光谷五路': ['光谷五路（有轨电车）', 'Guanggu 5th Road (tram)']}} for l in ('WHL1', 'WHL2')},
             'WHKG': {'rename': {'高新二路': ['高新二路（空轨）', 'Gaoxin 2nd Road (Sky Train)'], '高新四路': ['高新四路（空轨）', 'Gaoxin 4th Road (Sky Train)']},
                      'note': 'Suspended sightseeing monorail along the Optics Valley green corridor, about 8:00–20:00. Its own fare.'},
             'en': {'华中大': 'Huazhong University (HUST)', '步行街省中医院': 'Pedestrian Street / Hubei TCM Hospital', '城铁汤逊湖': 'Tangxunhu Railway Station',
                    '华为武汉基地': 'Huawei Wuhan Base', '光谷植物园': 'Optics Valley Botanical Garden', '车轮广场': 'Wheel Square', '武汉商学院': 'Wuhan Business University'}},
        farenote={'WHKG': 'own sightseeing fare (check at the station)'},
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
           'BJS1': 40, 'BJT1': 20, 'BJXJ': 20, 'BJYF': 45, 'BJ18': 55, 'BJ22': 67},   # Line 22: 37 minutes from Yanjiao to Hongmiao, about 74 for the whole line
    ab={'BJSDJ': 'CAE', 'BJDXJ': 'DAE', 'BJCP': 'CP', 'BJFS': 'FS', 'BJDX': 'DX', 'BJYZ': 'YZ', 'BJXJ': 'XJ', 'BJYF': 'YF'},
    zhn={'BJSDJ': '首都机场线', 'BJDXJ': '大兴机场线', 'BJCP': '昌平线', 'BJFS': '房山线', 'BJDX': '大兴线', 'BJYZ': '亦庄线',
         'BJXJ': '西郊线', 'BJYF': '燕房线', 'BJS1': 'S1线', 'BJT1': '亦庄T1线'},
    pay='In Alipay or WeChat, search <b>北京地铁</b> or open the <b>亿通行</b> mini-program for the Beijing ride code (乘车码). '
        'Ticket machines sell single tickets, and the 北京一卡通 Yikatong card works too. Airport express lines have their own fares.',
    tips={'BJ:3号航站楼': 'Capital Airport Express trains run Terminal 3 → Terminal 2 → Sanyuanqiao → Dongzhimen → Beixinqiao, then back.'},
    pop=[],
    fix={'BJDX': {'add': [['义和庄', {'zh': '生物医药基地', 'en': 'Biomedical Base', 'll': [39.685106, 116.315674]}]]},   # Wikidata lacks it (update check, Dec 2026)
         'BJ1': {'drop': ['53号']}, 'BJ17': {'add': [['红军营', '望京西']]}, 'BJBT': {'skip': True}, 'BJ3': {'drop': ['甘家口']},
         'BJ13': {'drop': ['东北旺', '回龙观西大街']},   # Line 18's, not Line 13's
         'BJT1': {'kind': 'tram'}, 'BJXJ': {'kind': 'tram'},
         # since 26 December 2026: Line 22, its stop on Line 14, and the new name of 通州北关 on Line 6
         'names': {'通州北关': ['运河商务区', 'Yunhe Shangwuqu']}, 'en': {'管庄': 'Guanzhuang'},
         'BJ14': {'add': [['金台路', {'zh': '红庙', 'en': 'Hongmiao', 'll': [39.914571, 116.472061]}]]},
         'BJ22': {'note': 'The five stations in Hebei (Yanjiao to Qixinzhuang) check who you are at the gate: link your passport to your ticket or ride code first, in the 亿通行 app, at a ticket machine or at the counter.'},
         '+': {'BJ22': {'name': 'Line 22', 'from': 'BJ6', 'color': 'f4c1ca', 'seq': [
             {'zh': '红庙', 'en': 'Hongmiao', 'll': [39.914571, 116.472061]}, {'zh': '慈云寺', 'en': 'Ciyunsi', 'll': [39.91426, 116.48381]}, {'zh': '甘露园', 'en': 'Ganluyuan', 'll': [39.91569, 116.51524]},
             {'zh': '定福庄', 'en': 'Dingfuzhuang', 'll': [39.91491, 116.55805]}, '管庄', {'zh': '永顺', 'en': 'Yongshun', 'll': [39.91201, 116.6357]}, '通州北关', {'zh': '芙蓉西路', 'en': 'Furong Xilu', 'll': [39.910322, 116.679352]},
             '北运河东', {'zh': '潞源', 'en': 'Luyuan', 'll': [39.908944, 116.715469]}, {'zh': '潞源东', 'en': 'Luyuan East', 'll': [39.909303, 116.732508]}, {'zh': '燕郊', 'en': 'Yanjiao', 'll': [39.931843, 116.810418]},
             {'zh': '神威大街', 'en': 'Shenwei Dajie', 'll': [39.970904, 116.806523]}, {'zh': '潮白大街', 'en': 'Chaobai Dajie', 'll': [39.990858, 116.805167]}, {'zh': '高楼', 'en': 'Gaolou', 'll': [40.002042, 116.853997]},
             {'zh': '齐心庄', 'en': 'Qixinzhuang', 'll': [39.993442, 116.940017]}, {'zh': '马坊物流港', 'en': 'Mafang Logistics Port', 'll': [40.05157, 116.99401]}, {'zh': '马昌营', 'en': 'Machangying', 'll': [40.1422, 117.0171]},
             {'zh': '国农港', 'en': 'Agricultural Innovation Hub', 'll': [40.148851, 117.062241]}, {'zh': '平谷', 'en': 'Pinggu', 'll': [40.14861, 117.08909]}]}}},
    map=None,
)

CITIES['SH'] = dict(
    prov='SH', en='Shanghai', zh='上海', sys='Shanghai Metro', source='wikidata:Q462201',
    fare=dict(tiers=[[6, 3]], top=4, step=[10, 1]),
    farenote={'SHCFS': 'Maglev ¥50 one way, ¥40 with a same-day air ticket', 'SHJCX': 'Airport Link Line ¥4–26 by distance'},
    hours=[5.5, 23],
    speed={'SHCFS': 200, 'SHJCX': 105, 'SH16': 65, 'SH17': 55, 'SH11': 50, 'SH2': 42, 'SH5': 45, 'SH18': 40, 'SHPJ': 25, 'SHT1': 20, 'SHT2': 20},
    ab={'SHCFS': 'MAG', 'SHJCX': 'AL', 'SHPJ': 'PJ', 'SHT1': 'T1', 'SHT2': 'T2'},
    zhn={'SHCFS': '磁浮线', 'SHJCX': '市域机场线', 'SHPJ': '浦江线', 'SH5B': '5号线支线', 'SH10B': '10号线支线', 'SH11B': '11号线支线', 'SHT1': '松江有轨电车T1', 'SHT2': '松江有轨电车T2'},
    pay='In Alipay or WeChat, search <b>上海地铁</b> (or use the Metro大都会 app) for the Shanghai ride code (乘车码). '
        'Ticket machines sell single tickets, the 上海公共交通卡 card works, and gates marked with a card logo take contactless bank cards. '
        'The Maglev sells its own tickets at its stations.',
    tips={
        'SH:浦东1号2号航站楼': 'Pudong Airport: Line 2 is slow to the city (about 1 hour 15 minutes to People’s Square). The Maglev runs to '
                            'Longyang Road in about 8 minutes, then change to Lines 2, 7, 16 or 18. The Airport Link Line (市域机场线) goes to Hongqiao in about 40 minutes.',
        'SH:虹桥火车站': 'Hongqiao railway station and Hongqiao Airport Terminal 2 are next to each other, one stop apart on Lines 2 and 10.',
    },
    pop=[['SH:人民广场', 'SH:迪士尼', 'People’s Square → Disneyland'], ['SH:虹桥火车站', 'SH:南京东路', 'Hongqiao station → the Bund']],
    fix={'names': {'政立路': ['上海财经大学', 'Shanghai University of Finance and Economics']},
         'SH11': {'rename': {'陈翔路': ['陈翔公路', 'Chenxiang Highway']}, 'seq': ['嘉定北', '嘉定西', '白银路', '嘉定新城', '马陆', '陈翔路', '南翔', '桃浦新村', '武威路', '祁连山路', '李子园',
                          '上海西站', '真如', '枫桥路', '曹杨路', '隆德路', '江苏路', '交通大学', '徐家汇', '上海游泳馆', '龙华', '云锦路',
                          '龙耀路', '东方体育中心', '三林', '三林东', '浦三路', '康恒路', '御桥', '罗山路', '秀沿路', '康新公路', '迪士尼']},
         'SHJCX': {'note': 'The fast line between the two airports: Hongqiao Terminal 2 to Pudong Terminals 1 and 2 in about 40 minutes, with a train about every 15 minutes.'},
         '+': {'SHJCX': dict(name='Airport Link Line', color='#3d6b8a', **{'from': 'SH16'}, seq=['虹桥2号航站楼', '中春路', '景洪路', {'zh': '三林南', 'en': "South Sanlin", 'll': [31.128013, 121.482021]}, {'zh': '康桥东', 'en': "East Kangqiao", 'll': [31.148434, 121.612788]},
                                                                                             {'zh': '上海国际旅游度假区', 'en': "Shanghai International Resort", 'll': [31.158524, 121.675912]}, '浦东1号2号航站楼']),
               'SH11B': dict(name='Line 11 (branch to Huaqiao)', **{'from': 'SH11'}, seq=[
             '花桥', '光明路', '兆丰路', '安亭', '上海汽车城', '昌吉东路',
             {'zh': '上海赛车场', 'en': 'Shanghai Circuit', 'll': [31.33385, 121.22166]}, '嘉定新城'])}},
    map=None,
)

CITIES['CQ'] = dict(
    prov='CQ', en='Chongqing', zh='重庆', sys='Chongqing Rail Transit', source='wikidata:Q1190894',
    fare=dict(tiers=[[6, 2], [11, 3], [17, 4], [24, 5], [32, 6], [41, 7], [51, 8], [63, 9], [75, 10]], top=11, step=[15, 1]),
    hours=[6.5, 22.5],
    speed={'CQ2': 30, 'CQ3': 34, 'CQ4': 50, 'CQ6': 45, 'CQ10': 50, 'CQ15': 55, 'CQSJT': 65, 'CQSJTB': 60, 'CQGB': 45, 'CQ18': 45},
    ab={'CQH': 'L', 'CQSJT': 'BT', 'CQSJTB': 'JT', 'CQGB': '6G', 'CQBSY': 'BS'},
    zhn={'CQBSY': '璧山云巴', 'CQH': '环线', 'CQSJT': '璧铜线', 'CQSJTB': '江跳线', 'CQGB': '国博线', 'CQ6B': '6号线支线', 'CQ3B': '3号线空港支线'},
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
         'CQGB': {'name': 'Line 6 Expo branch'},
         'CQBSY': {'rename': {'1号地铁站': ['璧山', 'Bishan'], '成渝高铁站': ['璧山站', 'Bishan Railway Station']},
                   'note': 'Bishan Sky Shuttle (云巴): small driverless cars from Line 1’s Bishan station to Bishan railway station. Own fare (¥2).'}},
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
                                '火车南站 (Chengdu South), about 35 minutes. Line 19 goes to Shuangliu Airport.'},
    pop=[['CD:春熙路', 'CD:熊猫大道', 'Chunxi Road → Panda Base'], ['CD:天府机场1号2号航站楼', 'CD:春熙路', 'Tianfu Airport → Chunxi Road']],
    fix={'CD2': {'add': [['成都行政学院', {'zh': '龙泉驿火车站', 'en': 'Longquanyi Railway Station', 'll': [30.597628, 104.194153]}]]},   # new since 30 October 2026
         'CD19': {'add': [['蓝家店', {'zh': '天府（仅换乘）', 'en': 'Tianfu (change trains only)', 'll': [30.392792, 104.148605]}], ['天府（仅换乘）', '三岔'], ['三岔', '福田'], ['福田', '天府机场1号2号航站楼'], ['天府机场1号2号航站楼', '天府机场北']],
                  'note': 'Some trains end at Tianfu (天府): for Tianfu Airport, take one that goes to 天府机场北. A few direct trains link the two airports in about 30 minutes.'},   # runs on over Line 18's tracks
         'CD18': {'drop': ['倪家桥'], 'add': [['三岔', {'zh': '天府（仅换乘）', 'en': 'Tianfu (change trains only)', 'll': [30.392792, 104.148605]}]]},   # the northern extension isn't open: OSM's Line 18 starts at 火车南站
         'CD30': {'drop': ['石羊']},     # no links on Line 30: a future interchange. 分水 (after 玉石) and 玉虹路 are built but not open (line_status.json)
         'CD10': {'drop': ['文翁石室']},   # Line 10 ends at 武侯祠
         'CD6': {'add': [['钓鱼嘴', {'zh': '芦角', 'en': 'Lujiao', 'll': [30.43409, 104.035294]}]]}},   # 芦角: found by the update check (OSM + map gallery)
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
    fix={'HGHHHCJ': {'name': 'Hanghai Intercity'}, 'HGH9': {'add': [['御道', {'zh': '五堡', 'en': "Wubao", 'll': [30.28288, 120.237391]}], ['五堡', {'zh': '六堡', 'en': "Liubao", 'll': [30.288649, 120.246524]}]]},
         'HGH4': {'add': [['平安桥', {'zh': '独城生态公园', 'en': "Ducheng Ecological Park", 'll': [30.359497, 120.157472]}]]}},   # open since 26 July 2025
    map=None,
)

CITIES['NJ'] = dict(
    prov='JS', en='Nanjing', zh='南京', sys='Nanjing Metro', source='osm',
    fare=dict(tiers=[[10, 2], [16, 3], [22, 4], [30, 5], [38, 6], [48, 7], [58, 8], [70, 9]], top=10, step=[14, 1]),
    hours=[6, 23],
    speed={'NJS1': 75, 'NJS2': 70, 'NJS3': 65, 'NJS6': 70, 'NJS7': 70, 'NJS8': 70, 'NJS9': 75, 'NJNCX': 75, 'NJHX': 20, 'NJQL': 22},
    ab={'NJNCX': 'NC', 'NJHX': 'HX', 'NJQL': 'QL'}, zhn={'NJNCX': '宁滁线', 'NJS2': 'S2号线', 'NJS9': 'S9号线', 'NJHX': '河西有轨电车', 'NJQL': '麒麟有轨电车'},
    farenote={'NJNCX': 'the Ningchu line has its own fares (Chuzhou)'},
    pay='In Alipay or WeChat search <b>南京地铁</b> (or use the 与宁同行 app) for the Nanjing ride code (乘车码). Ticket machines sell single tickets, and the 金陵通 card works too.',
    tips={'NJ:南京南站': 'Nanjing South (high-speed trains): Lines 1, 3, S1 and S3. Line S1 goes to Lukou Airport in about 35 minutes.',
          'NJ:禄口机场': 'Lukou Airport: Line S1 to Nanjing South (南京南站), then Line 1 or 3 into the city.'},
    pop=[['NJ:南京南站', 'NJ:夫子庙', 'Nanjing South → Confucius Temple'], ['NJ:新街口', 'NJ:苜蓿园', 'Xinjiekou → Sun Yat-sen Mausoleum']],
    fix={'NJTHX': {'skip': True}, 'NJTQL': {'skip': True},   # the Hexi and Qilin trams: Wikidata has only a few stops; NJHX/NJQL (OSM) have them all
         'NJNCX': {'name': 'Ningchu line (Chuzhou)', 'note': 'Runs only inside Chuzhou (Anhui) for now: its Nanjing end is not open, so it does not meet the Nanjing Metro yet.'},
         'NJHX': {'rename': {'天保街': ['天保街（有轨电车）', 'Tianbaojie (tram)']},   # 900 m from Line 2's
                  'note': 'Hexi tram: Olympic Sports Center east gate (Line 2 元通 nearby) to Yuzui.'},
         'NJS2': {'name': 'Line S2 (to Ma\'anshan)'},
         '+': {'NJS9': {'name': 'Line S9', 'from': 'NJS1', 'color': '#f1bc1a', 'seq': ['翔宇路南',   # south of the area the city was built from (update check)
               {'zh': '铜山', 'en': 'Tongshan', 'll': [31.698252, 118.876663]}, {'zh': '石湫', 'en': 'Shiqiu', 'll': [31.642519, 118.902412]},
               {'zh': '明觉', 'en': 'Mingjue', 'll': [31.548557, 118.897285]}, {'zh': '团结圩', 'en': 'Tuanjiewei', 'll': [31.397959, 118.882774]},
               {'zh': '高淳', 'en': 'Gaochun', 'll': [31.343189, 118.872231]}]}}},
    map=None,
)

CITIES['SUZ'] = dict(
    prov='JS', en='Suzhou', zh='苏州', sys='Suzhou Rail Transit', source='osm',
    fare=dict(tiers=[[6, 2], [11, 3], [17, 4], [24, 5], [32, 6], [41, 7], [51, 8]], top=9, step=[10, 1]),
    hours=[6, 23],
    speed={'SUZ11': 50, 'SUZT1': 30, 'SUZT2': 33, 'SUZT2B': 33},
    ab={'SUZT1': 'T1', 'SUZT2': 'T2', 'SUZT2B': 'T2'}, zhn={'SUZT1': '有轨电车1号线', 'SUZT2': '有轨电车2号线', 'SUZT2B': '有轨电车2号线'},
    pay='In Alipay or WeChat search <b>苏州地铁</b> (or use the 苏e行 app) for the Suzhou ride code (乘车码). Ticket machines sell single tickets, and the 苏州通 card works too.',
    tips={'SUZ:花桥': 'Huaqiao is shared with Shanghai Line 11: change here for Shanghai (Anting, Jiading, the city centre). Shanghai uses its own ride code.',
          'SUZ:苏州火车站': 'Suzhou station: Lines 2 and 4. For the old town take Line 4 south to 乐桥, or walk 15 minutes.'},
    pop=[['SUZ:苏州火车站', 'SUZ:拙政园苏博', 'Suzhou station → Humble Administrator’s Garden'], ['SUZ:东方之门', 'SUZ:山塘街', 'Gate of the Orient → Shantang Street']],
    fix={'SUZT2B': {'note': 'Line 2 trains run either to Suzhou New District station or to Wenchang Road. Check the destination.'},
         'SUZ4B': {'skip': True},   # this branch has been part of Line 7 since December 2024
         'SUZ7': {'drop': ['白荡南'], 'add': [['常楼', {'zh': '登云', 'en': "Dengyun", 'll': [31.403173, 120.642127]}], ['积翠桥', '中央公园'], ['惹云桥', '黄天荡'], ['红庄', '蠡墅'], ['蠡墅', '石湖莫舍'], ['石湖莫舍', '越溪'], ['越溪', '文溪路'], ['文溪路', '天鹅荡路'], ['天鹅荡路', '苏州湾北'], ['苏州湾北', '木里']],
                  'note': 'On weekday mornings and evenings a few trains run through between Line 4 and Muli (木里): check the 往 sign.'}, 'names': {'东兴路西': ['群力', 'Qunli']},   # 白荡南 is built but not open
         'SUZ11': {'note': 'Line 11 runs from Hengshan (横山) over Line 3’s tracks to Kunshan and Huaqiao (花桥), where it meets Shanghai Line 11.'}},
    map=None,
)

CITIES['XA'] = dict(
    prov='SN', en='Xi\'an', zh='西安', sys='Xi\'an Metro', source='osm',
    fare=dict(tiers=[[6, 2], [11, 3], [16, 4], [23, 5], [30, 6]], top=7, step=[9, 1]),
    hours=[6, 23.5],
    speed={'XA14': 60, 'XA16': 55, 'XAXAGX': 32},
    ab={'XAXAGX': 'YB'}, zhn={'XAXAGX': '高新云巴'},
    pay='In Alipay or WeChat search <b>西安地铁</b> for the Xi\'an ride code (乘车码). Ticket machines sell single tickets, and the 长安通 card works too.',
    tips={'XA:西安北站': 'Xi\'an North (high-speed trains): Lines 2, 4 and 14. Line 14 goes to Xianyang Airport in about 30 minutes.',
          'XA:秦陵西': 'For the Terracotta Army: the museum is about 2 km from the station. Take a shuttle bus or taxi from outside.'},
    pop=[['XA:西安北站', 'XA:钟楼', 'Xi\'an North → Bell Tower'], ['XA:钟楼', 'XA:大雁塔', 'Bell Tower → Big Wild Goose Pagoda']],
    fix={'XAXAGX': {'name': 'Gaoxin Sky Shuttle', 'kind': 'tram', 'note': 'Small driverless trains on a raised track (云巴).'},
         'XATCLYG': {'skip': True}},   # the lake's trackless tram: its sister line stopped in January 2026 and nobody could confirm that this one still runs
    map=None,
)

CITIES['CS'] = dict(
    prov='HN', en='Changsha', zh='长沙', sys='Changsha Metro', source='osm',
    fare=dict(tiers=[[4, 2], [8, 3], [12, 4], [18, 5], [24, 6]], top=7, step=[8, 1]),
    farenote={'CSCFJC': 'Maglev ¥20 one way', 'CSY1': 'Dawangshan Sky Shuttle ¥20 a ride'},
    hours=[6.5, 23],
    speed={'CSCFJC': 100, 'CSY1': 25, 'CS6': 50},
    ab={'CSCFJC': 'Mag', 'CSY1': 'Y1'}, zhn={'CSCFJC': '磁浮快线', 'CSY1': '大王山云巴'},
    pay='In Alipay or WeChat search <b>长沙地铁</b> for the Changsha ride code (乘车码). Ticket machines sell single tickets, and the 长沙通 card works too. The Maglev takes the same code.',
    tips={'CS:长沙火车南站': 'Changsha South (high-speed trains): Lines 2 and 4, and the Maglev to the airport (8 minutes, ¥20).',
          'CS:黄花机场T1T2': 'Huanghua Airport: the Maglev to Changsha South is fastest; Line 6 goes straight into the city centre.'},
    pop=[['CS:长沙火车南站', 'CS:五一广场', 'Changsha South → Wuyi Square'], ['CS:黄花机场T1T2', 'CS:橘子洲', 'Airport → Orange Isle']],
    fix={'CS2': {'drop': ['邵家湾', '长沙火车西站']},   # built but not open (line_status.json)
         'CSCFJC': {'name': 'Maglev Express', 'rename': {'磁浮高铁站': ['长沙火车南站', 'Changsha South Railway Station'],
                                                     '磁浮机场': ['黄花机场T1T2', 'Huanghua Airport T1 & T2'], '磁浮㮾梨': ['㮾梨', 'Langli']}},
         'CSY1': {'name': 'Dawangshan Sky Shuttle', 'kind': 'tram', 'drop': ['植物公园'], 'rename': {'大王山': ['欢乐海洋公园', 'Joy Ocean Park']},   # Line 3's 大王山 is 1 km away
                  'note': 'Small driverless trains on a raised track (云巴), about every 30 minutes on weekdays, 7:00–20:00. ¥20 a ride. They stop in snow and ice.'}},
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
    fix={'names': {'后胡': ['双湖大道', 'Shuanghu Avenue']}, 'ZZ5': {'color': '#4ba946'}, 'ZZ4': {'add': [['龙湖北', {'zh': '金融岛北', 'en': "Financial Island North", 'll': [34.8174, 113.7291]}]]},
         'ZZ9': {'add': [['港区会展', {'zh': '郑州航空港站', 'en': "Zhengzhou Hangkonggang Railway Station", 'll': [34.488467, 113.926769]}]]},
         'ZZZXX': {'name': 'Zhengxu Line (to Xuchang)', 'add': [['新郑机场', {'zh': '长安路南', 'en': "Chang'an Road South", 'll': [34.53382, 113.82678]}]]}, 'en': {'新郑机场': 'Xinzheng Airport'}},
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
         'QDTR1': {'name': 'Chengyang Tram'}, 'en': {'胶东机场': 'Jiaodong Airport'},
         # on to 世博园 (change to Line 11) since 26 December 2026
         'QD2': {'add': [['李村公园', {'zh': '下王埠', 'en': 'Xiawangbu', 'll': [36.176477, 120.428642]}], ['下王埠', {'zh': '佛耳崖', 'en': "Fo'erya", 'll': [36.177267, 120.443283]}], ['佛耳崖', {'zh': '长涧', 'en': 'Changjian', 'll': [36.178745, 120.455856]}],
                         ['长涧', {'zh': '上臧', 'en': 'Shangzang', 'll': [36.178572, 120.46521]}], ['上臧', {'zh': '李家上流', 'en': 'Lijia Shangliu', 'll': [36.17836, 120.4767]}], ['李家上流', {'zh': '南王家上流', 'en': 'Nanwangjia Shangliu', 'll': [36.185896, 120.484116]}],
                         ['南王家上流', {'zh': '毕家上流', 'en': 'Bijia Shangliu', 'll': [36.189316, 120.494232]}], ['毕家上流', '世博园']]}},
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
    fix={'WXS1': {'drop': ['霞客湾科学城']},   # still being built
         'WX4': {'drop': ['锡士路', '无锡新区', '新安', '交响音乐厅', '华庄', '瑞景道'], 'add': [[None, {'zh': '瑞景道', 'en': "Ruijing Road", 'll': [31.481935, 120.332651]}], [None, {'zh': '华庄', 'en': "Huazhuang", 'll': [31.483924, 120.342916]}], [None, {'zh': '交响音乐厅', 'en': "Symphony Hall", 'll': [31.486773, 120.358523]}],
                 [None, {'zh': '新安', 'en': "Xin'an", 'll': [31.489978, 120.370663]}], [None, {'zh': '无锡新区', 'en': "Wuxi New District", 'll': [31.4996, 120.387502]}], [None, {'zh': '锡士路', 'en': "Xishi Road", 'll': [31.509875, 120.396417]}]]},   # open since 14 December 2026; Wikidata has them without a position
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
    fix={'HFS1': {'add': [['省中医院西区', '五里墩']]},   # since 26 December 2026
         'HF7': {'seq': [{'zh': '徽富路', 'en': 'Huifu Road', 'll': [31.742689, 117.318672]}, '嵩山路', '紫庐', {'zh': '广西路', 'en': 'Guangxi Road', 'll': [31.742691, 117.285866]}, '要素大市场', {'zh': '习友路', 'en': 'Xiyou Road', 'll': [31.757969, 117.264786]}, {'zh': '清潭路', 'en': 'Qingtan Road', 'll': [31.755411, 117.254227]}, {'zh': '耕耘路', 'en': 'Gengyun Road', 'll': [31.761831, 117.244736]}, {'zh': '石门路', 'en': 'Shimen Road', 'll': [31.772827, 117.244827]}, '天都路', {'zh': '莲花路', 'en': 'Lianhua Road', 'll': [31.77833, 117.225861]}, '徽园', '繁华大道', '翡翠公园']},   # Wikidata mixes in another alignment: the stations follow OSM's Line 7
         'HF6': {'seq': ['青龙岗', '合肥七中', '量子科学中心', '科大先研院', '北雁湖', '开福寺', '梦城', '松荫桥', '洪岗', '陆军兵种大学', '南七里', '市第三医院', '卫岗', '朱岗', '尧渡河路', '唐大楼', '市儿童医院', '钢红', '大兴集', '伏龙', '龙塘']},   # 市博物馆 (after 市儿童医院) is built but not open (line_status.json)
         'HF8': {'drop': ['四牌楼', '望湖城西', '南站南广场', '清水冲', '九联圩']},   # future extension: no links on Line 8
         # HF7's names in OpenStreetMap and Wikidata are the ones from the building time; these are on the signs since it opened on 1 July 2026
         'names': {'莲花路': ['明珠广场', 'Mingzhu Square'], '石门路': ['南艳湖北', 'Nanyan Lake North'], '耕耘路': ['一六八中学', 'No. 168 High School'], '清潭路': ['合肥大学', 'Hefei University'],
                   '习友路': ['南艳湖南', 'Nanyan Lake South'], '广西路': ['滨湖医院', 'Binhu Hospital'], '徽富路': ['省文化和非遗馆', 'Provincial Culture and Heritage Hall'], '丙子埠': ['丙子铺', 'Bingzipu'], '省行政中心东': ['省政务中心东', 'Provincial Government Center East']}},
    map=None,
)

CITIES['JN'] = dict(
    prov='SD', en='Jinan', zh='济南', sys='Jinan Metro', source='wikidata',
    fare=dict(tiers=[[6, 2], [12, 3], [19, 4], [27, 5], [36, 6]], top=7, step=[10, 1]), hours=[6, 22.5],
    speed={'JNJY': 75, 'JN1': 55, 'JNYB': 28}, ab={'JNJY': 'JY', 'JNYB': 'YB'}, zhn={'JNJY': '济阳线', 'JNYB': '云巴线'},
    pay='In Alipay or WeChat search <b>济南地铁</b> for the Jinan ride code (乘车码). Ticket machines sell single tickets.',
    tips={'JN:济南西站': 'Jinan West (high-speed trains from Beijing and Shanghai): Line 1. Jinan’s old centre (Quancheng Square, Baotu Spring) has no metro yet: take a taxi or bus.',
          'JN:济南东站': 'Jinan East (high-speed trains): Lines 3 and 6 and the Jiyang line.',
          'JN:遥墙机场南': 'Jinan Airport: this is the station for Terminal 1. The last stop, Yaoqiang Airport (遥墙机场), is for the high-speed trains.'},
    pop=[['JN:济南西站', 'JN:千佛山', 'Jinan West → Thousand Buddha Mountain'], ['JN:遥墙机场南', 'JN:济南东站', 'Airport → Jinan East']],
    fix={'JNYB': {'note': 'Jinan Sky Shuttle (云巴): a loop of small driverless cars through the Gaoxin and Tangye districts in the east.'},
         'JN3': {'add': [[None, {'zh': '遥墙机场', 'en': 'Yaoqiang Airport', 'll': [36.855696, 117.20462]}]]},   # since 26 December 2026, with the new name of 机场南
         'names': {'机场南': ['遥墙机场南', 'Yaoqiang Airport South'], '大杨庄': ['大杨', 'Dayang'], '春暄路': ['春喧路', 'Chunxuan Road'], '茂陵山': ['茂岭山', 'Maolingshan'], '凤凰路': ['凤凰北路', 'Fenghuang North Road'], '春风悦动公园': ['春风跃动公园', 'Chunfeng Yuedong Park']}},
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
    fix={'SYT5': {'rename': {'综合保税区': ['浑南综合保税区', 'Hunnan Bonded Zone']}, 'name': 'Tram 5', 'note': 'Hunnan tram: Olympic Center (奥体中心) to Lishizhai (李石寨) in Fushun. Tram Lines 1–4 and 6 are suspended.'}},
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
    fix={'FZ6': {'seq': ['十八孔闸', {'zh': '文武砂·国际学校', 'en': 'Wenwusha / International School', 'll': [25.874387, 119.600148]}, '沙尾', '滨海中央商务区', {'zh': '万沙·三中滨海', 'en': 'Wansha', 'll': [25.898266, 119.606178]}, '万寿', '下吴', '沙京', '鹤上', '吴航', '十洋', '郑和', '航城', '营前', '下洋', '梁厝', '樟岚', '林浦', '潘墩']}, 'FZBHK': {'name': 'Binhai Express (airport)'}},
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
    speed={'DL3': 60, 'DL3B': 60, 'DL12': 70, 'DL13': 70, 'DLT202': 18}, zhn={'DL3B': '3号线支线', 'DLT202': '202路有轨电车'}, ab={'DLT202': '202'},
    pay='In Alipay or WeChat search <b>大连地铁</b> for the Dalian ride code (乘车码). Ticket machines sell single tickets, and the 明珠卡 card works too.',
    tips={'DL:大连北站': 'Dalian North (high-speed trains): Lines 1 and 2.',
          'DL:机场': 'Zhoushuizi Airport: Line 2 to the city centre (中山广场) in about 30 minutes.'},
    pop=[['DL:大连北站', 'DL:中山广场', 'Dalian North → Zhongshan Square'], ['DL:中山广场', 'DL:星海广场', 'Zhongshan Square → Xinghai Square']],
    fix={'names': {'凌水': ['海事大学', 'Maritime University'], '南松路': ['虹锦路', 'Hongjin Road']},
         'DLT202': {'seq': ['兴工街', '锦辉商城', '解放广场', '功成街', '和平广场', '会展中心', '星海广场', '化物所', '大医二院', '星海公园', '黑石礁',
                            '学苑广场地铁站', '海事大学', '万达广场', '七贤岭地铁站', '中国华录', '七贤岭', '河口', '小平岛前'],
                    'rename': {'学苑广场地铁站': ['学苑广场', 'Xueyuan Square'], '七贤岭地铁站': ['七贤岭站', 'Qixianling (metro)']},
                    'note': 'Street tram from Xinggong Street along Xi’an Road and Zhongshan Road to Xiaopingdao. Flat fare ¥2. Old tram 201 (Haizhiyun Park – Xinggong Street) is not included yet.'}},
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

CITIES['WZ'] = dict(
    prov='ZJ',
    en='Wenzhou',
    zh='温州',
    sys='Wenzhou Rail Transit',
    fare={'tiers': [[6, 2], [12, 3], [19, 4], [27, 5], [36, 6], [46, 7]], 'top': 8, 'step': [12, 1]},
    hours=[6, 22.5],
    speed={'WZS1': 75, 'WZS2': 75},
    ab={'WZS1': 'S1', 'WZS2': 'S2'},
    zhn={'WZS1': 'S1线', 'WZS2': 'S2线'},
    pay='In Alipay or WeChat search <b>温州轨道</b> for the Wenzhou ride code (乘车码). Ticket machines sell single tickets.',
    tips={'WZ:机场': 'Longwan Airport: Line S1 west to Wenzhou South (动车南站) or across to Lines S2 north.', 'WZ:动车南站': 'Wenzhou South (high-speed trains): Line S1.'},
    pop=[['WZ:动车南站', 'WZ:机场', 'Wenzhou South → Airport']],
    fix={'WZS2': {'name': 'Line S2'}},
    source='wikidata', map=None,
)

CITIES['SX'] = dict(
    prov='ZJ',
    en='Shaoxing',
    zh='绍兴',
    sys='Shaoxing Metro',
    fare={'tiers': [[6, 2], [11, 3], [17, 4], [24, 5], [32, 6]], 'top': 7, 'step': [9, 1]},
    hours=[6, 22.5],
    zhn={'SX1B': '1号线支线'},
    pay='In Alipay or WeChat search <b>绍兴地铁</b> for the Shaoxing ride code (乘车码). Ticket machines sell single tickets.',
    tips={'SX:姑娘桥': 'Guniangqiao: Shaoxing Line 1 meets Hangzhou Line 5 here. Change trains and pay again: Hangzhou has its own ride code.', 'SX:绍兴北站': 'Shaoxing North (high-speed trains): the Line 1 branch (1号线支线). Check the 往 sign: Line 1 trains run on two routes.'},
    pop=[['SX:火车站', 'SX:鲁迅故里', 'Shaoxing station → Lu Xun’s Hometown']],
    fix={'SX1B': {'name': 'Line 1 (Shaoxing North branch)'}},   # 张墅 on Line 1 is built but not open
    source='wikidata', map=None,
)

CITIES['JH'] = dict(
    prov='ZJ',
    en='Jinhua',
    zh='金华',
    sys='Jinhua Rail Transit',
    fare={'tiers': [[6, 2], [12, 3], [19, 4], [27, 5], [36, 6], [46, 7]], 'top': 8, 'step': [12, 1]},
    hours=[6, 22],
    speed={'JHJYD': 75, 'JHYD': 75},
    ab={'JHJYD': 'JY', 'JHYD': 'YD'},
    zhn={'JHJYD': '金义线', 'JHYD': '义东线'},
    pay='In Alipay or WeChat search <b>金华轨道</b> for the Jinhua ride code (乘车码). Ticket machines sell single tickets.',
    tips={'JH:秦塘': 'Qintang: change between the Jinyi line (to Jinhua) and the Yidong line (to Yiwu station and Hengdian).', 'JH:横店高铁站': 'For Hengdian World Studios: take a taxi or bus from the station (about 5 km).'},
    pop=[['JH:金华站', 'JH:国际商贸城', 'Jinhua station → Yiwu International Trade City'], ['JH:义乌高铁站', 'JH:横店高铁站', 'Yiwu station → Hengdian']],
    fix={'JHJYD': {'seq': ['金华站', '双溪西路', '八一南街', '万达广场', '大堰河街', '轨道大厦', '金华南站', '塘雅', '综保区', '新区', '东华街', '义亭', '官塘', '稠江', '绣湖', '秦塘'], 'name': 'Jinyi Line'}, 'JHJYDB': {'skip': True}, '+': {'JHYD': {'name': 'Yidong Line', 'zh': '义东线', 'from': 'JHJYD', 'seq': ['义乌高铁站', '凌云', '春晗', '秦塘', '国际商贸城', '浙医四院', '江东', '木雕城', '歌山路', '人民路', '会展中心', '体育馆', '横店高铁站', '明清宫'], 'color': '#00a0e9'}}},
    source='wikidata', map=None,
)

CITIES['TZ'] = dict(
    prov='ZJ',
    en='Taizhou',
    zh='台州',
    sys='Taizhou Rail Transit',
    fare={'tiers': [[6, 2], [12, 3], [19, 4], [27, 5], [36, 6], [46, 7]], 'top': 8, 'step': [12, 1]},
    hours=[6, 22],
    speed={'TZS1': 75},
    ab={'TZS1': 'S1'},
    zhn={'TZS1': 'S1线'},
    pay='In Alipay or WeChat search <b>台州轨道</b> for the Taizhou ride code (乘车码). Ticket machines sell single tickets.',
    tips={'TZ:台州火车站': 'Taizhou station (high-speed trains): Line S1 south to Wenling.'},
    pop=[['TZ:台州火车站', 'TZ:温岭火车站', 'Taizhou station → Wenling']],
    source='wikidata', map=None,
)

CITIES['CHZ'] = dict(
    prov='JS',
    en='Changzhou',
    zh='常州',
    sys='Changzhou Metro',
    fare={'tiers': [[6, 2], [11, 3], [17, 4], [24, 5], [32, 6]], 'top': 7, 'step': [9, 1]},
    hours=[6, 22.5],
    pay='In Alipay or WeChat search <b>常州地铁</b> for the Changzhou ride code (乘车码). Ticket machines sell single tickets.',
    tips={'CHZ:常州火车站': 'Changzhou station: Line 1. Changzhou North (high-speed trains) is at the line’s north end (常州北站).'},
    pop=[['CHZ:常州北站', 'CHZ:南大街', 'Changzhou North → Nandajie'], ['CHZ:常州火车站', 'CHZ:红梅公园', 'Changzhou station → Hongmei Park']],
    source='wikidata', map=None,
)

CITIES['XZ'] = dict(
    prov='JS',
    en='Xuzhou',
    zh='徐州',
    sys='Xuzhou Metro',
    fare={'tiers': [[6, 2], [11, 3], [17, 4], [24, 5], [32, 6]], 'top': 7, 'step': [9, 1]},
    hours=[6, 22.5],
    pay='In Alipay or WeChat search <b>徐州地铁</b> for the Xuzhou ride code (乘车码). Ticket machines sell single tickets.',
    tips={'XZ:徐州东站': 'Xuzhou East (high-speed trains): Line 1 into the centre (彭城广场, about 25 minutes).'},
    pop=[['XZ:徐州东站', 'XZ:彭城广场', 'Xuzhou East → Pengcheng Square'], ['XZ:徐州火车站', 'XZ:淮塔', 'Xuzhou station → Huaihai Campaign Memorial']],
    source='wikidata', map=None,
)

CITIES['NT'] = dict(
    prov='JS',
    en='Nantong',
    zh='南通',
    sys='Nantong Rail Transit',
    fare={'tiers': [[6, 2], [11, 3], [17, 4], [24, 5], [32, 6]], 'top': 7, 'step': [9, 1]},
    hours=[6, 22.5],
    pay='In Alipay or WeChat search <b>南通地铁</b> for the Nantong ride code (乘车码). Ticket machines sell single tickets.',
    tips={'NT:南通西站': 'Nantong West (high-speed trains to Shanghai): Line 1.'},
    pop=[['NT:南通火车站', 'NT:北大街', 'Nantong station → Beidajie']],
    source='wikidata', map=None,
)

CITIES['LY'] = dict(
    prov='HA',
    en='Luoyang',
    zh='洛阳',
    sys='Luoyang Subway',
    fare={'tiers': [[6, 2], [11, 3], [17, 4], [24, 5], [32, 6]], 'top': 7, 'step': [9, 1]},
    hours=[6.5, 22.5],
    pay='In Alipay or WeChat search <b>洛阳地铁</b> for the Luoyang ride code (乘车码). Ticket machines sell single tickets.',
    tips={'LY:龙门高铁站': 'Luoyang Longmen (high-speed trains): Line 2. The Longmen Grottoes are about 6 km south: take a bus or taxi.'},
    pop=[['LY:龙门高铁站', 'LY:洛邑古城', 'Longmen station → Luoyi Ancient City'], ['LY:洛阳火车站', 'LY:王城公园', 'Luoyang station → Wangcheng Park']],
    source='wikidata', map=None,
)

CITIES['HRB'] = dict(
    prov='HL',
    en='Harbin',
    zh='哈尔滨',
    sys='Harbin Metro',
    fare={'tiers': [[9, 2], [15, 3], [22, 4], [30, 5]], 'top': 6, 'step': [10, 1]},
    hours=[5.5, 22.5],
    pay='In Alipay or WeChat search <b>哈尔滨地铁</b> for the Harbin ride code (乘车码). Ticket machines sell single tickets.',
    tips={'HRB:哈尔滨西站': 'Harbin West (high-speed trains): Line 3.', 'HRB:中央大街': 'Central Street (中央大街) and the Songhua River are a few minutes’ walk north.'},
    pop=[['HRB:哈尔滨站', 'HRB:中央大街', 'Harbin station → Central Street'], ['HRB:哈尔滨西站', 'HRB:博物馆', 'Harbin West → Museum']],
    source='wikidata', map=None,
)

CITIES['CC'] = dict(
    prov='JL',
    en='Changchun',
    zh='长春',
    sys='Changchun Rail Transit',
    fare={'tiers': [[6, 2], [11, 3], [17, 4], [24, 5], [32, 6]], 'top': 7, 'step': [9, 1]},
    hours=[5.5, 22],
    pay='In Alipay or WeChat search <b>长春轨道</b> for the Changchun ride code (乘车码). Ticket machines sell single tickets.',
    ab={'CCT54': '54', 'CCT55': '55'}, zhn={'CCT54': '54路有轨电车', 'CCT55': '55路有轨电车'}, speed={'CCT54': 15, 'CCT55': 15},
    tips={'CC:长春站': 'Changchun station: Lines 1, 3 and 4. Changchun West (长春西站, high-speed trains) is on Line 6.'},
    pop=[['CC:长春站', 'CC:人民广场', 'Changchun station → People’s Square'], ['CC:长春站', 'CC:长影世纪城', 'Changchun station → Changying Century City']],
    fix={'CCT54': {'note': 'Historic street tram (1941) from Xi’an Avenue to Gongnong Avenue.'},
         'CCT55': {'note': 'Street tram from Changchun West station along Nanyang Road to Gongnong Avenue, sharing tram 54’s track east of Nanyang Road.'},
         'CC1': {'add': [[None, {'zh': '红石', 'en': "Hongshi", 'll': [43.771929, 125.320692]}], [None, {'zh': '兴创路（国际博览中心北）', 'en': "Xingchuang Road (Expo Centre North)", 'll': [43.760565, 125.32091]}],
                         [None, {'zh': '兴博路（国际博览中心南）', 'en': "Xingbo Road (Expo Centre South)", 'll': [43.754307, 125.321073]}], [None, {'zh': '兴启路（国医中心）', 'en': "Xingqi Road", 'll': [43.745557, 125.321305]}]]},   # new since 21 December 2026
         'CC5': {'add': [['红旗街', {'zh': '长影旧址博物馆', 'en': 'Changchun Film Studio Museum', 'll': [43.857438, 125.288795]}]]}, 'CC6': {'add': [['樱花街', {'zh': '亚泰足球基地', 'en': 'Yatai Football Base', 'll': [43.770103, 125.388554]}]]}},
    source='wikidata', map=None,
)

CITIES['GY'] = dict(
    prov='GZH',
    en='Guiyang',
    zh='贵阳',
    sys='Guiyang Metro',
    fare={'tiers': [[6, 2], [11, 3], [17, 4], [24, 5], [32, 6]], 'top': 7, 'step': [9, 1]},
    hours=[6.5, 22.5],
    speed={'GYS1': 55},
    ab={'GYS1': 'S1'},
    zhn={'GYS1': 'S1线'},
    pay='In Alipay or WeChat search <b>贵阳地铁</b> for the Guiyang ride code (乘车码). Ticket machines sell single tickets.',
    tips={'GY:贵阳北站': 'Guiyang North (most high-speed trains): Line 1.', 'GY:龙洞堡机场': 'Longdongbao Airport: Line 2 into the city.'},
    pop=[['GY:贵阳北站', 'GY:河滨公园', 'Guiyang North → Riverside Park'], ['GY:龙洞堡机场', 'GY:贵阳火车站', 'Airport → Guiyang station']],
    fix={'GY3': {'seq': ['洛湾', '东风', {'zh': '师范学院', 'en': 'Guizhou Education University', 'll': [26.639122, 106.791241]}, '高新路', '新添', {'zh': '顺海', 'en': 'Shunhai', 'll': [26.62648, 106.74351]}, '茶店', '大营坡', '贵医', '北京路', '黔灵山公园', '延安西路', '松花路', '花果园', '五里冲', '太慈桥', '皂角井', '四方河', '甘荫塘', '中曹司', '十里河滩', '孔学堂', '贵州大学', '花溪公园', '学士路', '明珠大道', '花溪南站', '浪风关', '桐木岭']}},
    source='wikidata', map=None,
)

CITIES['WHU'] = dict(
    prov='AH',
    en='Wuhu',
    zh='芜湖',
    sys='Wuhu Rail Transit',
    fare={'tiers': [[6, 2], [11, 3], [17, 4], [24, 5], [32, 6]], 'top': 7, 'step': [9, 1]},
    hours=[6.5, 22],
    pay='In Alipay or WeChat search <b>芜湖轨道</b> for the Wuhu ride code (乘车码). Ticket machines sell single tickets.',
    tips={'WHU:芜湖火车站': 'Wuhu station (high-speed trains): Line 1. Both Wuhu lines are monorails.'},
    pop=[['WHU:芜湖火车站', 'WHU:鸠兹广场', 'Wuhu station → Jiuzi Square']],
    fix={'WHU1': {'note': 'Monorail.'}, 'WHU2': {'note': 'Monorail.'}},
    source='wikidata', map=None,
)

CITIES['NC'] = dict(
    prov='JX',
    en='Nanchang',
    zh='南昌',
    sys='Nanchang Metro',
    fare={'tiers': [[6, 2], [11, 3], [17, 4], [24, 5], [32, 6]], 'top': 7, 'step': [9, 1]},
    hours=[6, 23],
    pay='In Alipay or WeChat search <b>南昌地铁</b> for the Nanchang ride code (乘车码). Ticket machines sell single tickets.',
    tips={'NC:南昌西站': 'Nanchang West (most high-speed trains): Lines 2 and 4.', 'NC:昌北机场': 'Changbei Airport: Line 1 to the city centre (八一广场) in about 50 minutes.'},
    pop=[['NC:南昌西站', 'NC:八一广场', 'Nanchang West → Bayi Square'], ['NC:八一广场', 'NC:滕王阁', 'Bayi Square → Tengwang Pavilion']],
    fix={'NC1': {'drop': ['瑶湖定修段']}, 'names': {'斗柏路': ['柏岗', 'Baigang'], '振兴大道': ['复兴大道东', 'Fuxing Avenue East'], '岱山': ['邓埠', 'Dengbu'], '二七北路': ['上沙沟', 'Shangshagou']}},
    source='wikidata', map=None,
)

CITIES['SJZ'] = dict(
    prov='HE',
    en='Shijiazhuang',
    zh='石家庄',
    sys='Shijiazhuang Metro',
    fare={'tiers': [[6, 2], [11, 3], [17, 4], [24, 5], [32, 6]], 'top': 7, 'step': [9, 1]},
    hours=[6, 22.5],
    pay='In Alipay or WeChat search <b>石家庄地铁</b> for the Shijiazhuang ride code (乘车码). Ticket machines sell single tickets.',
    tips={'SJZ:石家庄站': 'Shijiazhuang station (high-speed trains): Lines 2 and 3.'},
    pop=[['SJZ:石家庄站', 'SJZ:博物院', 'Shijiazhuang station → Hebei Museum']],
    # Line 1 at both ends since 26 December 2026 (three of the four positions are within about 200 m)
    fix={'names': {'塔坛': ['塔谈', 'Tatan']},
         'SJZ1': {'add': [[None, {'zh': '上庄', 'en': 'Shangzhuang', 'll': [38.0353, 114.3775]}], [None, {'zh': '槐安西路', 'en': "Huai'an Road West", 'll': [38.021, 114.376]}],
                          ['福泽', {'zh': '东上泽', 'en': 'Dongshangze', 'll': [38.165, 114.616]}], ['东上泽', {'zh': '东洋', 'en': 'Dongyang', 'll': [38.18, 114.6229]}]]}},
    source='wikidata', map=None,
)

CITIES['TY'] = dict(
    prov='SXI',
    en='Taiyuan',
    zh='太原',
    sys='Taiyuan Metro',
    fare={'tiers': [[6, 2], [11, 3], [17, 4], [24, 5], [32, 6]], 'top': 7, 'step': [9, 1]},
    hours=[6, 22.5],
    pay='In Alipay or WeChat search <b>太原地铁</b> for the Taiyuan ride code (乘车码). Ticket machines sell single tickets.',
    fix={'TY2': {'add': [['通达街', {'zh': '化章西街', 'en': "Huazhang West Street", 'll': [37.717921, 112.561809]}]]}},   # open since 25 May 2025
    tips={'TY:太原南站': 'Taiyuan South (high-speed trains): Line 1.', 'TY:武宿1号2号航站楼': 'Wusu Airport: Line 1 to the city centre.'},
    pop=[['TY:太原南站', 'TY:双塔', 'Taiyuan South → Twin Pagodas'], ['TY:武宿1号2号航站楼', 'TY:五一广场', 'Airport → Wuyi Square']],
    source='wikidata', map=None,
)

CITIES['LZ'] = dict(
    prov='GS',
    en='Lanzhou',
    zh='兰州',
    sys='Lanzhou Metro',
    fare={'tiers': [[6, 2], [11, 3], [17, 4], [24, 5], [32, 6]], 'top': 7, 'step': [9, 1]},
    hours=[6.5, 22.5],
    pay='In Alipay or WeChat search <b>兰州轨道</b> for the Lanzhou ride code (乘车码). Ticket machines sell single tickets.',
    tips={'LZ:兰州西站北广场': 'Lanzhou West (high-speed trains): Line 1.', 'LZ:东方红广场': 'For the Yellow River and Zhongshan Bridge, walk about 15 minutes north.'},
    pop=[['LZ:兰州西站北广场', 'LZ:东方红广场', 'Lanzhou West → Dongfanghong Square']],
    source='wikidata', map=None,
)

CITIES['URC'] = dict(
    prov='XJ',
    en='Ürümqi',
    zh='乌鲁木齐',
    sys='Ürümqi Metro',
    fare={'tiers': [[6, 2], [11, 3], [17, 4], [24, 5], [32, 6]], 'top': 7, 'step': [9, 1]},
    hours=[8, 23.5],
    zhn={'URCGJJ': '机场捷运'},
    ab={'URCGJJ': 'APM'},
    pay='In Alipay or WeChat search <b>乌鲁木齐地铁</b> for the Ürümqi ride code (乘车码). Ticket machines sell single tickets.',
    tips={'URC:国际机场': 'Diwopu Airport: Line 1 to the city centre (南门, about 45 minutes). The airport shuttle (Airport MRT) links the terminals. Trains start late: Xinjiang keeps Beijing time.'},
    pop=[['URC:国际机场', 'URC:二道桥', 'Airport → Erdaoqiao (Grand Bazaar)']],
    fix={'URCGJJ': {'name': 'Airport shuttle'}}, farenote={'URCGJJ': 'the airport shuttle between terminals is free'}, speed={'URCGJJ': 30},
    source='wikidata', map=None,
)

CITIES['HET'] = dict(
    prov='NM',
    en='Hohhot',
    zh='呼和浩特',
    sys='Hohhot Metro',
    fare={'tiers': [[6, 2], [11, 3], [17, 4], [24, 5], [32, 6]], 'top': 7, 'step': [9, 1]},
    hours=[6.5, 22],
    pay='In Alipay or WeChat search <b>呼和浩特地铁</b> for the Hohhot ride code (乘车码). Ticket machines sell single tickets.',
    fix={'names': {'内蒙古博物院': ['内蒙古大剧院', 'Inner Mongolia Grand Theatre'], '坝堰': ['白塔', 'Baita']}},   # new names since 26 November 2026: the museum and the airport moved
    tips={'HET:呼和浩特东站': 'Hohhot East (high-speed trains): Line 1. The new Shengle Airport has no metro yet: airport express buses leave from the south square here.'},
    pop=[['HET:呼和浩特东站', 'HET:新华广场', 'Hohhot East → Xinhua Square']],
    source='wikidata', map=None,
)

# Tram-only cities (lines from OpenStreetMap: tools/osm_line.py and tools/named_line.py). Trams cost ¥2 in the app.
_TRAMPAY = ('Pay as you board: coins or a ¥ note may not be accepted, so use the city’s ride code in Alipay or WeChat '
            '(search the tram’s name) or the city transport card.')
CITIES['HS'] = dict(
    prov='HB', en='Huangshi', zh='黄石', sys='Huangshi Tram', source='osm', hours=[6.5, 21.5],
    ab={'HST1': 'T1'}, zhn={'HST1': '有轨电车T1线'}, speed={'HST1': 25},
    pay=_TRAMPAY,
    tips={'HS:黄石北站': 'Huangshi North (high-speed trains from Wuhan, about 35 minutes): the tram stop is outside the station.'},
    pop=[['HS:黄石北站', 'HS:奥体中心', 'Huangshi North → Olympic Sports Center']],
    # eight stops were renamed on 16 May 2024
    fix={'names': {'桂林南路': ['老年大学', 'University for the Elderly'], '理工学院': ['湖北理工学院', 'Hubei Polytechnic University'], '湖北师范大学': ['湖北师范大学', 'Hubei Normal University'],
                   '黄石二中': ['黄石二中', 'Huangshi No. 2 High School'], '华侨城恐龙奇域': ['华侨城恐龙奇域', 'OCT Dinosaur Park'], '华侨城恐龙水世界': ['华侨城恐龙水世界', 'OCT Dinosaur Water Park']},
         'HST1': {'seq': ['黄石大道', '湖北师范大学', '桂花路磁湖中学', '江家湾', '楠竹林', '饶家垄', '未苏湾', '理工学院', '黄石北站', '大泉路', '杭州西路',
                          '磁湖路', '大畈路', '白马路城发新时代', '黄石二中', '桂林南路', '黄石西站', '胡家湾', '钟山大道', '金山大道', '鹏程大道', '科技城',
                          '奥体中心', '经三路', '园博大道', '华侨城恐龙奇域', '华侨城恐龙水世界', '市民之家', '奥体公园'],
                  'note': 'Modern tram from Huangshi Avenue via Huangshi North station to the Olympic Park in Daye.'}},
    start='HS:黄石北站', map=None,
)
CITIES['SYA'] = dict(
    prov='HI', en='Sanya', zh='三亚', sys='Sanya Tram', source='osm', hours=[7, 22],
    ab={'SYAT1': 'T1'}, zhn={'SYAT1': '有轨电车T1线'}, speed={'SYAT1': 18},
    pay=_TRAMPAY,
    tips={'SYA:三亚火车站': 'Sanya station (trains round Hainan, and the ferry-train from the mainland): the tram starts outside.'},
    pop=[['SYA:三亚火车站', 'SYA:解放路', 'Sanya station → Jiefang Road (city centre)']],
    fix={'SYAT1': {'drop': ['跃进街', '建港路'], 'note': 'Tram from Sanya railway station along the Sanya River to Guangming Street, near Sanya Bay. The last two stops, Yuejin Street and Jiangang Road, are closed while a tunnel is built.'}},
    start='SYA:三亚火车站', map=None,
)
CITIES['TS'] = dict(
    prov='GS', en='Tianshui', zh='天水', sys='Tianshui Tram', source='osm', hours=[6.5, 21.5],
    ab={'TST1': 'T1', 'TST1B': 'T1'}, zhn={'TST1': '有轨电车1号线', 'TST1B': '有轨电车1号线（天水火车站—阳坡东）'}, speed={'TST1': 19, 'TST1B': 19},
    pay=_TRAMPAY,
    tips={'TS:天水火车站': 'Tianshui station (old line) in Maiji district. High-speed trains stop at Tianshui South (天水南): take the tram and change at Yangpo East (阳坡东).'},
    pop=[['TS:天水南站', 'TS:伏羲庙', 'Tianshui South → Fuxi Temple'], ['TS:天水火车站', 'TS:伏羲庙', 'Tianshui station → Fuxi Temple']],
    # the second part opened on 18 June 2025 and 26 September 2025, and the trams run on two routes since then. 高铁新城 (between 天水机场 and 天水南站) is only reserved. 分路口 and 花牛 aren't in OpenStreetMap: placed along its tracks
    fix={'TST1': {'name': 'Tianshui Tram (Jingkun Xijun – Fenlukou)', 'note': 'Tram through the city past the Fuxi Temple, Tianshui South (high-speed trains) and the airport. For Tianshui railway station, change at Yangpo East (阳坡东).',
                  'seq': [{'zh': '分路口', 'en': 'Fenlukou', 'll': [34.5423, 105.9112]}, {'zh': '花牛', 'en': 'Huaniu', 'll': [34.5447, 105.8845]}, {'zh': '天水机场', 'en': 'Tianshui Airport', 'll': [34.55529, 105.86354]}, {'zh': '天水南站', 'en': 'Tianshui South Railway Station', 'll': [34.55255, 105.85379]}, {'zh': '白崖村', 'en': 'Baiyacun', 'll': [34.56085, 105.84384]}, {'zh': '东二十里铺', 'en': 'Dongershilipu', 'll': [34.56286, 105.8362]},
                         '阳坡东', '藉河景观公园', '天秀大桥', '成纪新城', '县家路', '闫河村', '五里铺',
                         {'zh': '工业博物馆', 'en': 'Industrial Museum', 'll': [34.57767, 105.75755]}, {'zh': '诸葛军垒', 'en': 'Zhuge Junlei', 'll': [34.57388, 105.7418]}, {'zh': '农发行', 'en': 'Nongfahang', 'll': [34.57711, 105.73015]}, {'zh': '兰天广场', 'en': 'Lantian Square', 'll': [34.5753, 105.72174]}, {'zh': '伏羲庙', 'en': 'Fuxi Temple', 'll': [34.57143, 105.70825]}, {'zh': '天水师大', 'en': 'Tianshui Normal University', 'll': [34.57401, 105.69446]}, {'zh': '赤峪路', 'en': 'Chiyu Road', 'll': [34.57228, 105.6803]}, {'zh': '西十里', 'en': 'Xishili', 'll': [34.56881, 105.67048]}, {'zh': '机电学院', 'en': 'Jidian College', 'll': [34.56825, 105.6623]}, {'zh': '景坤西郡三中', 'en': 'Jingkun Xijun (No. 3 Middle School)', 'll': [34.56727, 105.65059]}]},
         'TST1B': {'note': 'Tram from Tianshui railway station to Yangpo East (阳坡东), where you change for the city, Tianshui South and the airport. For Maijishan Grottoes take a bus from the station.'},
         '+': {'TST1B': dict(name='Tianshui Tram (Tianshui station – Yangpo East)', **{'from': 'TST1'}, seq=['天水火车站', '麦积公交总站', '成纪新家园', '市一中', '铺经九路', '阳坡东'])}},
    start='TS:天水火车站', map=None,
)
CITIES['WYS'] = dict(
    prov='FJ', en='Wuyishan', zh='武夷山', sys='Wuyi Tram', source='osm', hours=[7, 21],
    ab={'WYST1': 'T1'}, zhn={'WYST1': '有轨电车1号线'}, speed={'WYST1': 40},
    pay=_TRAMPAY,
    tips={'WYS:南平市高铁站': 'Nanping City station (high-speed trains from Fuzhou, Xiamen and Shanghai) is next to the tram terminus.'},
    pop=[['WYS:南平市高铁站', 'WYS:武夷山', 'Nanping City station → Wuyishan scenic area']],
    fix={'WYST1': {'drop': ['固县'], 'note': 'Tourist tram from Nanping City (high-speed) station to the Wuyishan scenic area, about 40 minutes.'}},
    start='WYS:南平市高铁站', map=None,
)
CITIES['HUA'] = dict(
    prov='JS', en='Huai’an', zh='淮安', sys='Huai’an Tram', source='osm', hours=[6.5, 21.5],
    ab={'HUAT1': 'T1'}, zhn={'HUAT1': '有轨电车1号线'}, speed={'HUAT1': 20},
    pay=_TRAMPAY,
    tips={'HUA:南门': 'Nanmen (South Gate) is near Zhou Enlai’s memorial and the old town.'},
    pop=[['HUA:南门', 'HUA:体育馆', 'South Gate → Gymnasium']],
    fix={'HUAT1': {'note': 'Tram through the city centre from Nanmen (south gate) to the Gymnasium.'}},
    start='HUA:南门', map=None,
)
CITIES['JIX'] = dict(
    prov='ZJ', en='Jiaxing', zh='嘉兴', sys='Jiaxing Tram', source='osm', hours=[6.5, 21.5],
    ab={'JIXT1': 'T1'}, zhn={'JIXT1': '有轨电车T1线'}, speed={'JIXT1': 20},
    pay=_TRAMPAY,
    tips={'JIX:嘉兴南站': 'Jiaxing South (high-speed trains from Shanghai and Hangzhou): the tram goes north to Jiaxing station and the old town.'},
    pop=[['JIX:嘉兴南站', 'JIX:嘉兴火车站', 'Jiaxing South → Jiaxing station']],
    fix={'JIXT1': {'note': 'Tram from Jiaxing South (high-speed) station via the Central Park and South Lake to Jiaxing station and Zhongshan Road.'}},
    start='JIX:嘉兴南站', map=None,
)

# Built-in cities (Guangdong, Hong Kong, Macau): fixes for their lines from OpenStreetMap (cities/CODE.osm.json)
BASEFIX = {
    'GZ': {'GZTHP2': {'rename': {'地铁香雪': ['地铁香雪站', 'Xiangxue (Metro)']}}},
    'HK': {'HKTRAM': {'note': 'Hong Kong Tramways ("ding ding"): double-deck trams along the north shore of Hong Kong Island. Board at the back, pay HK$3.3 at the front when you get off.'},
           'HKTRAMHV': {'note': 'Hong Kong Tramways ("ding ding") via the Happy Valley loop. Board at the back, pay HK$3.3 at the front when you get off.'},
           'HKLR751P': {'color': '#6f2c91'}},
}

# English for stations whose automatic name can't be read ("Shengrenminyiyuan", "Huayuan Road / Dong"); a name in a city's own fix wins
EN = {
    'NJ': {"南医大·江苏经贸学院": "Nanjing Medical University · Jiangsu Institute of Commerce", "湖南路・安工大": "Hunan Road · Anhui University of Technology", "湖北路・二中": "Hubei Road · No. 2 Middle School", "南京林业大学·新庄": "Nanjing Forestry University · Xinzhuang", "徐庄·苏宁总部": "Xuzhuang · Suning Headquarters", "保双街东": "Baoshuang Street East", "水街坊": "Shuijiefang", "河海大学·佛城西路": "Hohai University · Focheng West Road"},
    'SUZ': {"华元路东": "Huayuan Road East", "绣品街北": "Xiupin Street North"},
    'TY': {"武宿1号2号航站楼": "Wusu Airport T1 & T2"},
    'WHU': {"方特·徽州路": "Fantawild · Huizhou Road"},
    'XA': {"建筑科技大学·李家村": "Xi'an University of Architecture and Technology · Lijiacun", "省人民医院·黄雁村": "Provincial People's Hospital · Huangyancun", "交通大学·兴庆宫": "Jiaotong University · Xingqing Palace", "西电科大南校区·未来之瞳": "Xidian University South Campus · Weilaizhitong", "西工程大·西科大": "Xi'an Polytechnic University · Xi'an University of Science and Technology", "西安工大·武德路": "Xi'an Technological University · Wude Road", "省体育馆": "Shaanxi Gymnasium"},
    'ZZ': {"长安路北": "Chang'an Road North"},
    'JIX': {"有轨电车庆丰路基地": "Qingfeng Road Tram Depot", "庆丰路长水路": "Qingfeng Road / Changshui Road"},
    'HS': {"桂花路磁湖中学": "Guihua Road / Cihu Middle School", "白马路城发新时代": "Baima Road / Chengfa New Era"},
    'XM': {"软件园二期": "Software Park Phase II"},
    'GZ': {"香雪大道东": "Xiangxue Avenue East", "开源大道东": "Kaiyuan Avenue East"},
    'SZ': {"站前路东": "Zhanqian Road East"},
}
for _c, _v in EN.items():
    _f = CITIES[_c].setdefault('fix', {}) if _c in CITIES else BASEFIX.setdefault(_c, {})
    _f['en'] = {**_v, **_f.get('en', {})}

# Known gaps: what the app does not cover, shown on the city's Lines tab, in Help (What's missing) and when a search
# matches one of the keywords k. '*' = everywhere, 'R' = the trains. t is the text; keep it short and say what to do instead.
GAPS = {
    '*': [dict(t='Taiwan’s metros are not covered.', k=['taiwan', '台湾', '臺灣', '台北', '臺北', '高雄', 'taipei', 'kaohsiung']),
          dict(t='City buses and airport coaches are not included (apart from the Hong Kong–Zhuhai–Macau bridge bus). '
                 'Use a map app such as Amap 高德 for buses.', k=['city bus', 'airport bus', '公交', '机场大巴']),
          dict(t='The Fenghuang Ancient Town maglev (凤凰磁浮观光快线), a short sightseeing line in western Hunan, is not included.',
               k=['fenghuang', '凤凰磁浮', '凤凰古城'])],
    'R': [dict(t='Trains between regions are simplified: the main high-speed corridors and a few scenic lines, with their main stops. '
                 'Smaller stations and slower trains are left out: check your train in the Railway 12306 app.', k=['12306'])],
    'BJ': [dict(t='The Qianmen Street sightseeing tram (前门大街有轨电车, Qianmen to Zhushikou, about 1 km) is not included: walk along Qianmen Street instead.',
                k=['qianmen tram', '前门大街有轨电车', '前门有轨电车']),
           dict(t='Beijing’s suburban railways (市郊铁路: S2 to Badaling and Yanqing, the Sub-Centre, Huairou–Miyun and Tongzhou–Miyun lines) are not included. They have few trains a day: check the Railway 12306 app.',
                k=['suburban', '市郊铁路', 's2线', 'badaling', '八达岭', 'yanqing', '延庆'])],
    'SH': [dict(t='The Jinshan Railway (金山铁路, Shanghai South – Jinshanwei) is not included.', k=['jinshan', '金山铁路', '金山卫'])],
    'GY': [dict(t='Guiyang’s suburban ring railway (贵阳市域快铁) is not included: check the Railway 12306 app.', k=['市域快铁', 'suburban', '环城快铁'])],
    'CQ': [dict(t='The Yangtze River Cableway (长江索道) is not included. Its north station is a short walk from Xiaoshizi (小什字), Lines 1 and 6.',
                k=['cableway', '长江索道', '索道'])],
    'CD': [dict(t='The Dujiangyan M-TR sightseeing line (都江堰M-TR旅游客运专线) is not included.', k=['m-tr', 'mtr dujiangyan', '旅游客运专线']),
           dict(t='The Chengdu–Meishan line (S5, 成眉线) is not included.', k=['meishan', '眉山', '成眉'])],
    'DL': [dict(t='Tram 201 (Haizhiyun Park – Xinggong Street, via Dalian station and Zhongshan Square) is not included yet; tram 202 is.',
                k=['201', 'tram 201', '201路', '海之韵'])],
    'SY': [dict(t='Hunnan tram Lines 1, 2, 3, 4 and 6 are suspended, so only tram Line 5 is included.', k=['浑南有轨电车', 'hunnan tram'])],
    'XA': [dict(t='The Xi’an–Huxian suburban railway (西户铁路) is not included.', k=['huxian', '西户', '鄠邑', '户县']),
           dict(t='The trackless trams at Kunming Lake (昆明池智轨) are not included: the line from Doumen stopped in January 2026.', k=['kunming lake', '昆明池', '智轨'])],
    'DG': [dict(t='The Huawei Songshan Lake campus trams are for staff and invited visitors, so they are not included.', k=['huawei', '华为', '松山湖'])],
    'HK': [dict(t='The Peak Tram (山頂纜車, a funicular from Garden Road to Victoria Peak) and the Ngong Ping 360 cable car (from Tung Chung) are not included.',
                k=['peak tram', '山頂纜車', '山顶缆车', 'victoria peak', '太平山', 'ngong ping', '昂坪', '360'])],
}

# Train services between regions (not needed for trips inside one region)
RAIL = dict(id='CNR', en='China high-speed rail', zh='全国高铁',
            note='High-speed trains between provinces: Beijing, Shanghai, Wuhan, Xi’an, Chengdu, Kunming, Harbin, Ürümqi and more.',
            lines=[s[0] for s in __import__('rail_cn').SERVICES], pop=__import__('rail_cn').POP)

# system maps from the Rail Map Painter gallery (tools/rmp_maps.py writes maps/rmp.json)
import json as _json, os as _os
_rmp = _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..', 'maps', 'rmp.json')
for _c, _m in (_json.load(open(_rmp)) if _os.path.exists(_rmp) else {}).items():
    if _c in CITIES and not CITIES[_c].get('map'): CITIES[_c]['map'] = dict(file=_m['file'], note=_m['note'])


# English names that came through as a bare "North" or "Station" (search check, Dec 2026)
for _c, _en in {'CS': {'长沙火车站': 'Changsha Railway Station'}, 'KM': {'火车北站': 'Kunming North Railway Station'},
                'CD': {'火车北站': 'Chengdu North Railway Station', '火车南站': 'Chengdu South Railway Station'},
                'WZ': {'动车南站': 'Wenzhou South Railway Station'}, 'HF': {'姚公庙': 'Yaogongmiao'},
                'SX': {'火车站': 'Shaoxing Railway Station'},
                'BJ': {'3号航站楼': 'Capital Airport Terminal 3', '2号航站楼': 'Capital Airport Terminal 2'}}.items():
    CITIES[_c]['fix'] = dict(CITIES[_c].get('fix') or {})
    CITIES[_c]['fix']['en'] = {**CITIES[_c]['fix'].get('en', {}), **_en}
