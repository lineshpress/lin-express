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
    fix={'BJ1': {'drop': ['53号']}, 'BJBT': {'skip': True}, 'BJ3': {'drop': ['甘家口']},
         'BJT1': {'kind': 'tram'}, 'BJXJ': {'kind': 'tram'}},
    map=None,
)

# Train services between regions (not needed for trips inside one region)
RAIL = dict(id='CNR', en='China high-speed rail', zh='全国高铁',
            note='Trains between regions, e.g. Guangzhou or Shenzhen to Wuhan.',
            lines=['GZWH', 'SZWH'])
