"""Every mainland Chinese city with a metro / light-metro system, grouped by province, and the
Wikidata item of its system (looked up with --lookup and stored in source/cities/catalog.json).
Guangdong, Hong Kong and Macau are built into the app and not listed here.

  python3 source/tools/city_catalog.py --lookup     fill in / refresh the Wikidata ids
  python3 source/tools/city_catalog.py              list the catalogue and what is already built

City codes must not clash with the codes already used for Guangdong cities and railway towns
(see build_region.CITIES).
"""
import json, os, sys, time, urllib.parse, urllib.request

SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
OUT = os.path.join(SRC, 'cities', 'catalog.json')

PROVINCES = {
    'BJ': ('Beijing', '北京'), 'SH': ('Shanghai', '上海'), 'TJ': ('Tianjin', '天津'), 'CQ': ('Chongqing', '重庆'),
    'HB': ('Hubei', '湖北'), 'SC': ('Sichuan', '四川'), 'ZJ': ('Zhejiang', '浙江'), 'JS': ('Jiangsu', '江苏'),
    'SN': ('Shaanxi', '陕西'), 'HN': ('Hunan', '湖南'), 'HA': ('Henan', '河南'), 'SD': ('Shandong', '山东'),
    'LN': ('Liaoning', '辽宁'), 'YN': ('Yunnan', '云南'), 'HL': ('Heilongjiang', '黑龙江'), 'JL': ('Jilin', '吉林'),
    'FJ': ('Fujian', '福建'), 'GX': ('Guangxi', '广西'), 'GZP': ('Guizhou', '贵州'), 'AH': ('Anhui', '安徽'),
    'JX': ('Jiangxi', '江西'), 'HE': ('Hebei', '河北'), 'SXP': ('Shanxi', '山西'), 'GS': ('Gansu', '甘肃'),
    'XJ': ('Xinjiang', '新疆'), 'NM': ('Inner Mongolia', '内蒙古'),
}

# code, English, Chinese, province, search text for the system's Wikidata item
CATALOG = [
    ('BJ', 'Beijing', '北京', 'BJ', 'Beijing Subway'),
    ('SH', 'Shanghai', '上海', 'SH', 'Shanghai Metro'),
    ('TJ', 'Tianjin', '天津', 'TJ', 'Tianjin Metro'),
    ('CQ', 'Chongqing', '重庆', 'CQ', 'Chongqing Rail Transit'),
    ('WH', 'Wuhan', '武汉', 'HB', 'Wuhan Metro'),
    ('CD', 'Chengdu', '成都', 'SC', 'Chengdu Metro'),
    ('HGH', 'Hangzhou', '杭州', 'ZJ', 'Hangzhou Metro'),
    ('NB', 'Ningbo', '宁波', 'ZJ', 'Ningbo Rail Transit'),
    ('WZ', 'Wenzhou', '温州', 'ZJ', 'Wenzhou Rail Transit'),
    ('SX', 'Shaoxing', '绍兴', 'ZJ', 'Shaoxing Metro'),
    ('JH', 'Jinhua', '金华', 'ZJ', 'Jinhua Rail Transit'),
    ('TZ', 'Taizhou', '台州', 'ZJ', 'Taizhou Rail Transit'),
    ('NJ', 'Nanjing', '南京', 'JS', 'Nanjing Metro'),
    ('SUZ', 'Suzhou', '苏州', 'JS', 'Suzhou Rail Transit'),
    ('WX', 'Wuxi', '无锡', 'JS', 'Wuxi Metro'),
    ('CHZ', 'Changzhou', '常州', 'JS', 'Changzhou Metro'),
    ('XZ', 'Xuzhou', '徐州', 'JS', 'Xuzhou Metro'),
    ('NT', 'Nantong', '南通', 'JS', 'Nantong Rail Transit'),
    ('XA', "Xi'an", '西安', 'SN', "Xi'an Metro"),
    ('CS', 'Changsha', '长沙', 'HN', 'Changsha Metro'),
    ('ZZ', 'Zhengzhou', '郑州', 'HA', 'Zhengzhou Metro'),
    ('LY', 'Luoyang', '洛阳', 'HA', 'Luoyang Subway'),
    ('QD', 'Qingdao', '青岛', 'SD', 'Qingdao Metro'),
    ('JN', 'Jinan', '济南', 'SD', 'Jinan Metro'),
    ('SY', 'Shenyang', '沈阳', 'LN', 'Shenyang Metro'),
    ('DL', 'Dalian', '大连', 'LN', 'Dalian Metro'),
    ('KM', 'Kunming', '昆明', 'YN', 'Kunming Metro'),
    ('HRB', 'Harbin', '哈尔滨', 'HL', 'Harbin Metro'),
    ('CC', 'Changchun', '长春', 'JL', 'Changchun Rail Transit'),
    ('XM', 'Xiamen', '厦门', 'FJ', 'Xiamen Metro'),
    ('FZ', 'Fuzhou', '福州', 'FJ', 'Fuzhou Metro'),
    ('NN', 'Nanning', '南宁', 'GX', 'Nanning Metro'),
    ('GY', 'Guiyang', '贵阳', 'GZP', 'Guiyang Metro'),
    ('HF', 'Hefei', '合肥', 'AH', 'Hefei Metro'),
    ('WHU', 'Wuhu', '芜湖', 'AH', 'Wuhu Rail Transit'),
    ('NC', 'Nanchang', '南昌', 'JX', 'Nanchang Metro'),
    ('SJZ', 'Shijiazhuang', '石家庄', 'HE', 'Shijiazhuang Metro'),
    ('TY', 'Taiyuan', '太原', 'SXP', 'Taiyuan Metro'),
    ('LZ', 'Lanzhou', '兰州', 'GS', 'Lanzhou Metro'),
    ('URC', 'Ürümqi', '乌鲁木齐', 'XJ', 'Ürümqi Metro'),
    ('HET', 'Hohhot', '呼和浩特', 'NM', 'Hohhot Metro'),
]


def search(text):
    url = 'https://www.wikidata.org/w/api.php?' + urllib.parse.urlencode(
        {'action': 'wbsearchentities', 'search': text, 'language': 'en', 'limit': 5, 'format': 'json'})
    req = urllib.request.Request(url, headers={'User-Agent': 'metro-data-script/1.0 (offline transit guide)'})
    r = None
    for i in range(6):
        try:
            r = json.load(urllib.request.urlopen(req, timeout=60))
            if 'search' in r: return r['search']
        except Exception as e:
            r = e
        time.sleep(30 * (i + 1))
    raise RuntimeError(r)


def main():
    cat = json.load(open(OUT)) if os.path.exists(OUT) else {}
    if '--lookup' in sys.argv:
        for code, en, zh, pv, text in CATALOG:
            if cat.get(code, {}).get('qid') and code != 'TJ' and '--refresh' not in sys.argv: continue
            hits = search(text)
            good = [h for h in hits if any(w in h.get('description', '').lower() for w in ('rapid transit', 'metro', 'subway', 'rail transit', 'urban rail'))
                    and 'line' not in h.get('description', '').lower()[:12] and 'rolling stock' not in h.get('description', '').lower()]
            h = (good or hits or [{}])[0]
            cat[code] = dict(qid=h.get('id'), label=h.get('label'), desc=h.get('description'))
            print(f"{code:4} {text:28} -> {h.get('id')} {h.get('description', '')}")
            os.makedirs(os.path.dirname(OUT), exist_ok=True)
            json.dump(cat, open(OUT, 'w'), ensure_ascii=False, indent=1)
            time.sleep(8)
    else:
        for code, en, zh, pv, text in CATALOG:
            built = os.path.exists(os.path.join(SRC, 'cities', code + '.json')) or code == 'WH'
            print(f"{code:4} {en:13} {zh:5} {PROVINCES[pv][0]:15} {cat.get(code, {}).get('qid') or '?':11} {'built' if built else ''}")


if __name__ == '__main__':
    main()
