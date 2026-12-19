"""Region packs: which cities are downloadable instead of built in, and the per-city
settings the app needs for them (fares, hours, speeds, payment, tips, popular trips, map).

The built-in data is Guangdong + Hong Kong + Macau. Every city listed in CITIES becomes
packs/<ID>.json; RAIL lists the train services that join regions (packs/CNR.json).

fare: tiers [[up_to_km, yuan], ...]; past the last tier, 'top' yuan, plus 'step' [km, yuan]
      added for every further `km` (open-ended distance fares, e.g. Beijing).
hours: typical first and last departures, as decimal hours (24.5 = 00:30).
"""

PROVINCES = {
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

# Train services between regions (not needed for trips inside one region)
RAIL = dict(id='CNR', en='China high-speed rail', zh='全国高铁',
            note='Trains between regions, e.g. Guangzhou or Shenzhen to Wuhan.',
            lines=['GZWH', 'SZWH'])
