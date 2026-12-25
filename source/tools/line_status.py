"""Is every line and station in the app really running? The app must never send a person to a train that isn't there.

  python3 source/tools/line_status.py             the check: exits 1 when a line or station has no proof (offline, a second; every release runs it)
  python3 source/tools/line_status.py --fetch     download the Chinese Wikipedia page of every line and railway station again (slow: it keeps to
                                                  Wikipedia's limits; run it again to go on where it stopped), then look for signs of trouble
  python3 source/tools/line_status.py --look      only look again at the pages already downloaded
  python3 source/tools/line_status.py --accept    after reviewing: today is the day on which the lines with a good page were confirmed

source/line_status.json (committed) holds what is known:
  lines    {line id: [date it was last confirmed as running, page or source]}
  signs    {"station@line": what the pages say that needs an answer}: a grey row, 暂缓开通 (postponed), 停用 (out of use), 预留 (reserved) …
           {"+CITY:station@line": a station in the page's table that the app does not have on that line}
  events   {"date what opened, closed or got a new name in China": date}, from Wikipedia's list of the year; needs an answer from that day on
  answers  {sign or event: [why the app is right, [the signs that this answers]]}   a new sign about it needs a new answer
  shut     {"station@line" or a line id: why nobody can use it, with the source and date}: it must not be in the app
  again    {anything: date}: an answer that holds only until then, such as a station that is due to open. Look again, then change or drop the date
A sign or event without an answer, something from "shut" in the app, a date in "again" that has come, or a line that nobody confirmed for
four months stops the release.
Found by hand in December 2026: ten stations that never opened, two without trains, a tram that had stopped two years before, an airport
station shut since May, and (the other way round) two dozen open stations and two railways in Guangzhou that the app did not have.
"""
import datetime, functools, json, os, re, sys, time, urllib.error, urllib.parse, urllib.request
T = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, T)
SRC = os.path.join(T, '..'); OUT = os.path.join(SRC, 'line_status.json'); KNOWN = os.path.join(SRC, 'update_known.json'); PAGES = os.path.join(SRC, '.cache', 'line_pages.json')
import wd_places as WP, pack_meta as PM
UA = 'metro-data-script/1.0 (offline transit guide)'
MAXAGE, SOON = 120, 45      # days: older than this stops a release; older than this is said
CITY = {**{c: m['zh'] for c, m in PM.CITIES.items()}, 'GZ': '广州', 'SZ': '深圳', 'FS': '佛山', 'DG': '东莞', 'HK': '香港', 'MO': '澳门'}
# pages whose title doesn't follow from the city and the line's name; a + b: the line runs over both, so both pages are needed
TITLE = {'GZGF': '广佛地铁', 'GZAPM': '广州地铁APM线', 'GZ3N': '广州地铁3号线', 'GZ14B': '广州地铁14号线', 'SZ2': '深圳地铁2号线+深圳地铁8号线', 'SZ6B': '深圳地铁6号线支线', 'BJ1': '北京地铁1号线+北京地铁八通线', 'SUZ11': '苏州地铁11号线+苏州地铁3号线', 'FSTNH1': '南海有轨电车1号线', 'GZTHZ1': '海珠有轨电车1号线',
         'GZTHP1': '黄埔有轨电车1号线', 'GZTHP2': '黄埔有轨电车2号线', 'SZTLH1': '龙华有轨电车', 'SZTLH2': '龙华有轨电车', 'SZPSY': '坪山云巴1号线', 'HKTRAM': '香港电车', 'HKTRAMHV': '香港电车', 'HKEALB': '东铁线', 'HKEAL': '东铁线',
         'HKTKLB': '将军澳线', 'HKTKL': '将军澳线', 'HKISL': '港岛线', 'HKTWL': '荃湾线', 'HKKTL': '观塘线', 'HKTCL': '东涌线', 'HKAEL': '機場快綫 (港鐵)', 'HKDRL': '迪士尼线', 'HKTML': '屯马线', 'HKSIL': '南港岛线', 'MOTPL': '氹仔线',
         'MOSPV': '石排湾线', 'MOHQL': '横琴线', 'BJSDJ': '北京地铁首都机场线', 'BJDXJ': '北京地铁大兴机场线', 'SHCFS': '上海磁浮示范运营线', 'SHJCX': '上海轨道交通机场联络线', 'WHKG': '光谷空轨旅游线', 'WHCDT1': '武汉车都现代有轨电车',
         'CCT54': '长春有轨电车', 'CCT55': '长春有轨电车', 'CDR2B': '成都有轨电车蓉2号线', 'HST1': '黄石轨道交通', 'JNYB': '济南云巴1号线', 'NJNCX': '滁宁城际铁路', 'TST1': '天水有轨电车', 'TST1B': '天水有轨电车', 'SHT1': '松江有轨电车T1线', 'SHT2': '松江有轨电车T2线', 'HKTRAM': '香港电车车站列表', 'HKTRAMHV': '香港电车车站列表', 'URCGJJ': '乌鲁木齐地铁2号线',
         'WYST1': '南平市站至武夷山景区线', 'XAXAGX': '西安云巴'}
# railways: the page of each railway that the trains of this line run on
_R = '''XRL 广深港高速铁路|XRLHK 广深港高速铁路|XRLGZHK 广深港高速铁路|GSR 广深铁路|SUISHEN 穗深城际铁路|GZZH 广珠城际铁路|GZJM 广珠城际铁路|JZR 江湛铁路|GZHZ 广肇城际铁路,广惠城际铁路|GZDH 广州东环城际铁路|GZPL 琶莲城际铁路|GZQY 广清城际铁路
WUGUANG 京广高速铁路|GUIGUANG 贵广客运专线|NANGUANG 南广铁路|GUANGZHAN 广湛高速铁路|GUANGSHAN 广汕高速铁路,汕汕高速铁路|XIASHEN 厦深铁路|GZCS 厦深铁路|GANSHEN 赣深高速铁路|MEISHAN 梅汕客运专线|JINGGUANG 京广高速铁路
JINGSHEN 京广高速铁路,广深港高速铁路|JINGXI 京广高速铁路,徐兰高速铁路|JINGHU 京沪高速铁路|JINGHE 京沪高速铁路,合福高速铁路|JINGJIN 京津城际铁路|JINGQING 京沪高速铁路,济青高速铁路|HUNING 沪宁城际铁路|HUHANG 沪杭高速铁路|NINGHANG 宁杭高速铁路
HUSUTONG 沪苏通铁路|HUKUN 沪昆高速铁路|HANGSHEN 杭深铁路|HURONG 沪蓉高速铁路|SHANGHE 商合杭高速铁路|HANGHUANG 杭黄高速铁路|JINGGANG 昌九城际铁路,昌赣高速铁路,赣深高速铁路|XULAN 徐兰高速铁路|LANXIN 兰新客运专线|XICHENG 西成客运专线
CHENGYU 成渝高速铁路|CHENGGUI 成贵高速铁路|CHENGLE 成绵乐城际铁路|YUGUI 渝贵铁路|GUIGUANG2 贵广客运专线|GUILIN 贵广客运专线|HENGLIU 湘桂铁路|NANGUANG2 南广铁路|YUNGUI 云桂铁路|DALI 广大铁路,大丽铁路|ZHENGWAN 郑渝高速铁路
CHANGZHANG 常益长高速铁路,张吉怀高速铁路|SHITAI 石太客运专线|JINGBAO 京张高速铁路,张呼高速铁路|JINGHA 京哈高速铁路|HADA 哈大客运专线|HAINANE 海南东环铁路|HAINANW 海南西环铁路|QIONGZHOU 粤海铁路|QINGZANG 青藏铁路|WUHUANG 武冈城际铁路,武石城际铁路
XUYAN 徐盐高速铁路|LALIN 拉林铁路
GDSB 广深铁路,赣深高速铁路,广深港高速铁路|WUGUANG2 京广高速铁路|MEILONG 赣深高速铁路,梅龙高速铁路|GZMZ 广汕高速铁路,赣深高速铁路,梅龙高速铁路|XIONGSHANG 京雄商高速铁路,商合杭高速铁路|DATONG 京张高速铁路,大张高速铁路|DAXI 大西高速铁路
BAOYIN 包银高速铁路|YINXI 银西高速铁路|YINLAN 银兰高速铁路|XIYAN 西延高速铁路|WUXI 汉十高速铁路,武西高速铁路|XIKANG 西康高速铁路|HANYU 沪渝蓉高速铁路,郑渝高速铁路|YUXIANG 渝厦高速铁路,黔张常铁路|ZHANGJIHUAI 张吉怀高速铁路
GUINAN 贵南高速铁路|HANGWEN 杭温高速铁路,杭深铁路|HANGTAI 杭台高速铁路|HUSUHU 沪苏湖高速铁路|CHANGJINGHUANG 昌景黄高速铁路|CHIHUANG 池黄高速铁路,昌景黄高速铁路|CHUANQING 川青铁路|CHENGYI 成自宜高速铁路|YUYI 渝昆高速铁路
ZHONGLAO 昆玉铁路,玉磨铁路|LIXIANG 广大铁路,大丽铁路,丽香铁路|QINBEI 钦北铁路|DONGXING 广西沿海铁路,防东铁路|NANPING 南崇铁路|QINGYAN 青荣城际铁路|QINGWEI 青荣城际铁路|QINGRONG 青荣城际铁路|JIAOJI 胶济客运专线
JIQING 济青高速铁路|JIYAN 济青高速铁路,潍烟高速铁路|YANHAI 青盐铁路,盐通高速铁路,沪苏通铁路|LIANXU 连徐高速铁路|RILAN 日兰高速铁路|JIZHENG 济郑高速铁路|LIANZHEN 连镇铁路|NINGQI 宁启铁路|NINGAN 宁安客运专线|CHAOMA 巢马城际铁路
HUAIBENG 淮宿蚌城际铁路|HUAIFU 淮阜高速铁路|ZHENGFU 郑阜高速铁路,商合杭高速铁路|CHANGFU 向莆铁路|LONGXIA 龙厦铁路,赣龙铁路|JINGBAI 京哈高速铁路,沈白高速铁路|CHANGHUN 长珲城际铁路|DUNBAI 长珲城际铁路,敦白客运专线
HAMU 哈牡客运专线|HAQI 哈齐客运专线|HAYI 哈伊高速铁路|DANDA 丹大铁路|SHENDAN 沈丹客运专线|JINQIN 津秦客运专线,秦沈客运专线|JINGQIN 京唐城际铁路,津秦客运专线|CHENGKUN 成昆铁路|ANLIU 沪昆高速铁路,安六客运专线
DUNHUANG 兰新客运专线,敦煌铁路|TAIJIAO 郑太高速铁路|WUJIU 武九客运专线|CHANGJIU 昌九城际铁路|JINJIAN 杭黄高速铁路,金建高速铁路|LANYU 兰渝铁路,西成客运专线
HUNING2 沪宁城际铁路|HUSUTONG2 沪苏通铁路|HUHE 京沪高速铁路,合宁铁路|HUWU 京沪高速铁路,合宁铁路,合武铁路|HUKUN2 沪昆高速铁路|HUSUHU2 沪苏湖高速铁路,商合杭高速铁路|HUCHANG 沪苏湖高速铁路,杭黄高速铁路,昌景黄高速铁路,昌赣高速铁路,赣深高速铁路
HANGFU 沪昆高速铁路,金温铁路,杭深铁路|FUXIA 福厦高速铁路|XIASHEN2 厦深铁路|XIALONG 龙厦铁路|CHENGYU2 成渝高速铁路|YUGUANG 渝贵铁路,贵广客运专线|JINGJIN2 京津城际铁路|JINGXING 津兴城际铁路|SHANTOU 厦深铁路|CHENGGUI3 成贵高速铁路|CHENGKUN3 成渝高速铁路,渝贵铁路,沪昆高速铁路|CHENGXI 成昆铁路|HEHANG2 商合杭高速铁路,宁杭高速铁路|HUNING3 沪宁城际铁路,京沪高速铁路|CHANGGUI 沪昆高速铁路|HANXI 汉十高速铁路,武西高速铁路|HANGUANG 京广高速铁路|ZHENGHAN 京广高速铁路,沪蓉高速铁路|YIWU 沪蓉高速铁路|HANNAN 武九客运专线,武冈城际铁路,武石城际铁路|ZHENGWU 京广铁路|YULU 渝昆高速铁路|YUWAN 郑渝高速铁路|YUZUN 渝贵铁路|NINGHANG2 宁杭高速铁路,商合杭高速铁路|JINGCHANG2 京哈高速铁路|JINSHEN 津秦客运专线,秦沈客运专线|GUANGBEI 京广高速铁路,广深港高速铁路|GUANGCHAO 广汕高速铁路,汕汕高速铁路,厦深铁路|GUANGWEI 广汕高速铁路,汕汕高速铁路|GUANGFO 广茂铁路|BAIFO 广茂铁路|FUSHEN 福厦高速铁路,厦深铁路|MASU 宁安客运专线,沪宁城际铁路|JIYAN2 济青高速铁路,潍烟高速铁路|JIYAN3 胶济铁路,蓝烟铁路|SONGHANG 沪苏湖高速铁路,商合杭高速铁路|SONGNING 沪苏通铁路|TAIZHENG 郑太高速铁路|HUHE3 沪宁城际铁路,沪蓉高速铁路|HUHE2 沪宁城际铁路,沪蓉高速铁路|NANYING 合福高速铁路,沪昆高速铁路|LIANSU 连镇铁路,沪宁城际铁路|YANGHU 宁启铁路,沪苏通铁路|JIUJING 九景衢铁路|JINGRAO 九景衢铁路,合福高速铁路|LONGSAN 南三龙铁路,龙厦铁路|NINGXUAN 宁安城际铁路,商合杭高速铁路|GUANGLIU 南广铁路,柳梧铁路|HADA2 哈大客运专线|NINGYANG 连镇铁路|CHENGGUI2 成贵客运专线|GANSHEN2 赣深高速铁路|JILIAN 济青高速铁路,青盐铁路|JINGQING2 京沪高速铁路,济青高速铁路|SHANGFU 合福高速铁路|JIWEI 济青高速铁路,莱荣高速铁路|JIWEI2 胶济客运专线,莱荣高速铁路|JINCHANG 津秦客运专线,秦沈客运专线,哈大客运专线
JIAOJI2 京沪高速铁路,胶济客运专线|JIZHENG2 济郑高速铁路|JIZHENG3 济郑高速铁路|JIQING2 济青高速铁路|HEFU 郑阜高速铁路,商合杭高速铁路|HEHANG 商合杭高速铁路|WUGUANG3 京广高速铁路|XIYAN2 西延高速铁路|ZHONGLAO2 昆玉铁路,玉磨铁路'''
RAIL = {a: b.split(',') for a, b in (x.split(' ') for x in re.split(r'[|\n]', _R))}
BAD = r'暂缓|缓开|未开通|未启用|未开放|预留|未投入|停用|停运|停办|停止营运|停止运营|停止客运|暂停|临时关闭|不停靠|甩站|兴建中|建设中|施工中|在建|规划中|远期|拆除|废止'


def norm(z): return re.sub(r'(地铁站|站)$', '', WP.simplified(re.sub(r'[（(].*?[）)]', '', z)).replace('・', '·').replace('茘', '荔').replace(' ', ''))


def app(d=None):
    d = d or json.load(open(os.path.join(SRC, 'data_region.json')))
    return d, {s['id']: s for s in d['stations']}, {l['id']: l for l in d['lines']}


def titles(l):
    if l['kind'] == 'rail': return RAIL.get(l['id'], [])
    if l['id'] in TITLE: return [TITLE[l['id']]]
    if l['city'] == 'HK': return ['香港轻铁' + l['name'].split()[-1] + '线'] if 'Light Rail' in l['name'] else []
    c = CITY.get(l['city'], ''); zhn = (PM.CITIES.get(l['city'], {}).get('zhn') or {}).get(l['id']); m = re.search(r'Line (S?\d+|[A-Z]\d*)\b', l['name'])
    n = [m[1] + '号线'] if m else []
    if zhn: n = [zhn] + n
    return [c + sys + x for x in n for sys in ('地铁', '轨道交通', '')] + ([zhn] if zhn else [])


def ask(ts):
    """wikitext of up to 50 pages -> {title asked for: [title of the page, text]}; None: not now"""
    got, cont = {}, {}
    while True:
        q = dict(action='query', format='json', formatversion=2, prop='revisions', rvprop='content', rvslots='main', redirects=1, converttitles=1, titles='|'.join(ts), maxlag=5, **cont)
        try: r = json.load(urllib.request.urlopen(urllib.request.Request('https://zh.wikipedia.org/w/api.php', data=urllib.parse.urlencode(q).encode(), headers={'User-Agent': UA}), timeout=60))
        except urllib.error.HTTPError as e:
            w = int(e.headers.get('retry-after') or 30) + 2; print(f'  limit reached: {w} s', flush=True); time.sleep(min(w, 120)); continue
        except Exception as e: print('  ', type(e).__name__, flush=True); time.sleep(10); continue
        if 'query' not in r: time.sleep(10); continue
        q = r['query']; to = {}
        for k in ('normalized', 'converted', 'redirects'):
            for x in q.get(k, []): to[x['from']] = x['to']
        page = {p['title']: p['revisions'][0]['slots']['main']['content'] for p in q.get('pages', []) if p.get('revisions')}
        for t in ts:
            e = t; n = 0
            while e in to and n < 9: e = to[e]; n += 1
            if e in page: got[t] = [e, page[e]]
        cont = r.get('continue') or {}
        if not cont: return got
        time.sleep(3)


def years(): return [str((datetime.date.today() + datetime.timedelta(days=n)).year) for n in (-150, 0, 20)]


def fetch():
    d, S, L = app(); today = datetime.date.today().isoformat()
    P = json.load(open(PAGES)) if os.path.exists(PAGES) else {}
    if P.get('on') and (datetime.date.today() - datetime.date.fromisoformat(P['on'])).days > 20: P = {}
    P.setdefault('on', today); P.setdefault('text', {})
    want = [p for l in d['lines'] for t in titles(l) for p in t.split('+')] + [WP.simplified(s['zh']) + '站' for s in d['stations'] if s['id'].startswith('R:')] + [f'{y}年铁路' for y in years()]
    for step in ('pages', 'station lists'):
        if step == 'station lists':      # many pages keep the table of stations in a template
            want = [('Template:' + m) for x in P['text'].values() if x for m in re.findall(r'\{\{\s*(?:Template:|模板:)?([^{}|\n]*(?:车站列表|車站列表|站点列表|車站一覽|车站一览)[^{}|\n]*?)\s*(?:\||\}\})', x[1])]
        todo = [t for t in dict.fromkeys(want) if t not in P['text']]; print(step, len(todo), 'to get', flush=True)
        for i in range(0, len(todo), 40):
            b = todo[i:i + 40]; g = ask(b)
            for t in b: P['text'][t] = g.get(t)
            json.dump(P, open(PAGES, 'w'), ensure_ascii=False); print(' ', i + len(b), 'of', len(todo), flush=True); time.sleep(5)


CLOSED = r'暂缓|缓开|未能同步|未同步|未随|未能[^，。；]{0,8}(?:开通|启用)|未开通|未启用|未开放|未投入|停用|停办|停运|关闭|停业|封闭|(?:暂停|停止|终止|取消)[^，。；]{0,4}(?:营运|运营|服务|客运|载客|使用)|不停(?:靠|站)|甩站|越站|飞站|预留(?:车)?站|(?:需|须)?等待?至|后通|未建成|尚未'
FINE = r'疫情|出入口|\w口|通道|厕所|电梯|扶梯|站台门|屏蔽门|故障|事故|脱轨|暴雨|台风|水浸|积水|示威|暴力|纵火|首班|末班|隔离|封控|演练|试运行期间|贵宾'
GREY = r'(?i)(?:lightgr[ae]y|(?<![\w-])(?:light)?gr[ae]y(?![\w-])|silver|gainsboro|#(?:ccc(?:ccc)?|d3d3d3|dcdcdc|c0c0c0|ddd(?:ddd)?|bbb(?:bbb)?|aaa(?:aaa)?|999(?:999)?|a9a9a9|808080)\b)'


STEM = re.compile(r"(?i)('*)\s*(<del>|<s>)?\s*('*)(?:\{\{(?:stl|站|車站|车站)\|(?:[^|{}]*\|(?=[^|{}]))?([^|{}]+)[^{}]*\}\}|\[\[([^\[\]|]*?站)(?: *[（(][^\[\]|]*)?(?:\|([^\[\]]*))?\]\])")
HEAD = r'站名|名称|日期|时间|车站$|编号|位置|换乘|区段|线路|支线|方向'
SKIP = HEAD + r'|主线|大站|^直达$|^普通$|站台|单向|列表|[{}]|^暂|^大$|地[下上面]|高架|[侧岛]式|首班|末班|周|直达|通段|停靠|[一二三四]期|\d路$|^.{1,4}[省市区县镇]$|街道$'
FULL = {'SUISHEN', 'GZZH', 'GZHZ', 'GZQY', 'GZDH', 'GZPL', 'HAINANE'}      # railways on which the app has every station, like a metro line


def lacks(l, S, txt, today, city=(), mates=frozenset()):
    """stations in the page's tables of this line that the app doesn't have on it, unless the row says they aren't open yet: {name: row}
    city: the stations of the city's other lines; one of those counts only between two of our stops (or alone): trains often go on over another line
    mates: the stations of our other lines with the same page (branches)"""
    ours = {norm(z) for i in l['st'] for z in [S[i]['zh']] + S[i].get('al', [])}; out = {}
    later = lambda t: any(datetime.date(int(y), int(m or 12), min(int(e or 28), 28)) > today for y, m, e in re.findall(r'(20\d\d)[年|](?:(\d{1,2})[月|](?:(\d{1,2}))?)?', t))
    seen = set()
    for tab in re.findall(r'\{\|.*?\n\|\}', txt, flags=re.S):
        best = set(), []
        for find in (stem, bare):           # most tables link their stations; some just name them
            rows, carry = [], []
            for r in re.split(r'\n\|-', tab):
                r = re.sub(r'\[\[(?:File|文件|Image|图像|檔案):[^\]]*\]\]|\{\{(?:rint|rcb|rcr|ColorBull|纵书|Rail color box)[^{}]*\}\}', '', r); m = find(r)
                if not m: continue
                n, start, end, no = m; n = norm(re.sub(r"<[^>]*>|'", '', n)); rest = r[:start] + r[end:]; no = no or bool(re.search(GREY, r.split('\n', 1)[0]))
                if re.search('[↑↓↕]|直通运行|colspan="?(?:[4-9]|1\\d)', r[:start]): continue        # a line across the table: trains go on to another line
                carry = [k - 1 for k in carry if k > 1]; no = no or bool(carry)
                for c in re.split(r'\n[|!]|\|\||!!', rest):
                    t = re.sub(r'\[\[(?:[^\[\]|]*\|)?([^\[\]]*)\]\]', '' if len(c) > 60 else r'\1', c)
                    if not (later(t) or len(t) < 16 and re.search(CLOSED, t) or re.search(CLOSED + '|预留|建设中|在建|规划|拟建|待建|缓建|待定|预计|未知|招标|中标|搁置|筹备|取消|废除|员工|未动工|前期', re.sub(r'[（(][^（）()]*[）)]', '', t))): continue
                    no = True; w = re.search(r'rowspan\s*=\s*"?(\d+)', c)
                    if w and int(w[1]) > 1: carry.append(int(w[1]))
                rows.append((n, no, re.sub(r'\s+', ' ', re.sub(r'\{\{[^{}]*\}\}|\[\[|\]\]|style="[^"]*"', ' ', rest)).strip()[:90]))
            names = {n for n, _, _ in rows}; hit = names & ours
            if len(hit) >= min(3, len(l["st"])) and len(hit) >= .5 * min(len(ours), len(names)) and len(hit) > 1.3 * len(best[0]): best = hit, rows
        hit, rows = best; seen |= hit
        if not hit: continue
        at = [k for k, x in enumerate(rows) if x[0] in ours]; new = {x[0]: k for k, x in enumerate(rows) if x[0] and x[0] not in ours | mates and not x[1]}; other = [n for n in new if n in city]
        for n, k in new.items():
            if n not in other or len(other) < 3 or at[0] < k < at[-1]: out.setdefault(n, rows[k][2])
    zh = [{norm(z) for z in [S[i]['zh']] + S[i].get('al', [])} for i in l['st']]
    return out, sum(bool(z & seen) for z in zh) >= .6 * len(zh)


def stem(r):
    m = STEM.search(r); return m and (m[4] or m[6] or m[5], m.start(), m.end(), bool(m[2]) or m[1] == "''" or m[3] == "''")


def bare(r):
    """the first cell with a name in it, linked or not"""
    k = 0; cells = []
    for c in re.split(r'(\n[|!]|\|\||!!)', r): cells.append((k, k + len(c), c)); k += len(c)
    cells = [(x, y, re.sub(r'\[\[(?:[^\[\]|]*\|)?([^\[\]|]*)\]\]|<[^>]*>|\{\{[^{}]*\}\}', lambda m: m[1] or '', re.sub(r'^[^|\[{]*\|(?!\|)', '', c)).strip()) for x, y, c in cells]
    if sum(bool(re.search(HEAD, t)) for _, _, t in cells) > 1: return None
    for x, y, t in cells:
        if re.fullmatch(r"'*[^\s|!=]{1,18}'*", t) and han(t, re.search('[^\']|$', t).start()) and not re.search(SKIP, t.strip("'")): return t, x, y, t.startswith("''") and not t.startswith("'''")


def events(P):
    """{'2026-12-14 what happened': '2026-12-14'}: every line about China in the lists of the year"""
    out = {}
    for t, x in P.items():
        y = re.fullmatch(r'(20\d\d)年铁路', t)
        if not y or not x: continue
        month = day = None
        for r in WP.simplified(re.sub(r'<!--.*?-->|<ref\b[^>]*/>|<ref\b[^>]*>.*?</ref>', '', x[1], flags=re.S)).split('\n'):
            h = re.match(r'=+\s*(\d+)月', r)
            if h: month, day = int(h[1]), None
            m = re.match(r"\s*\*(?!\*).*?'''\s*(\d+)月(\d+)日", r)
            if m: month, day = int(m[1]), int(m[2])
            elif re.match(r'\s*\*(?!\*)', r): day = None
            if not month or not re.match(r'\s*\*', r) or not re.search(r'(?i)\{\{flagicon\|(?:China|CHN|PRC|Hong Kong|HKG|Macau|MAC)', r): continue
            end = (datetime.date(int(y[1]) + month // 12, month % 12 + 1, 1) - datetime.timedelta(days=1)).day
            z = re.sub(r"^[\s*：:，]+", '', re.sub(r"'''.*?'''|\{\{flagicon[^{}]*\}\}", '', re.sub(r'\{\{(?:stl|站)\|(?:[^|{}]*\|)?([^|{}]*)[^{}]*\}\}', r'\1', re.sub(r'\[\[(?:[^\[\]|]*\|)?([^\[\]|]*)\]\]', r'\1', r)))).strip()
            if z: on = f'{y[1]}-{month:02}-{day or end:02}'; out[f'{on} {z}'[:170]] = on
    return out


def han(t, k): return 0 <= k < len(t) and '\u4e00' <= t[k] <= '\u9fff'


def named(n, end, ok):
    """finds a station's name in a text -> matches (ok(text, match) decides; quicker than one big pattern for each station)"""
    p = re.compile(re.escape(n) + end)
    return lambda t: [m for m in p.finditer(t) if ok(t, m)] if n in t else []


def look(d=None, P=None, today=None):
    """-> {line id: page} for the lines whose page is there, {"station@line": [signs]}"""
    d, S, L = app(d); P = P if P is not None else json.load(open(PAGES))['text']; good, signs = {}, {}; today = today or datetime.date.today()
    clean = lambda t: re.sub(r'<!--.*?-->', '', re.sub(r'<ref\b[^>]*/>|<ref\b[^>]*>.*?</ref>', '', t, flags=re.S), flags=re.S)
    flat = lambda t: re.sub(r"\s+", ' ', re.sub(r"\[\[(?:[^\[\]|]*\|)?([^\[\]|]*)\]\]|'{2,}", r'\1', t)).strip()
    @functools.cache
    def body(t):
        x = P.get(t)
        if not x: return None
        s = x[1]
        for m in re.findall(r'\{\{\s*(?:Template:|模板:)?([^{}|\n]*(?:车站列表|車站列表|站点列表|車站一覽|车站一览)[^{}|\n]*?)\s*(?:\||\}\})', s): s += '\n' + ((P.get('Template:' + m) or ['', ''])[1])
        for u, v in (('{{=}}', '='), ('{{(!}}', '{|'), ('{{!)}}', '|}'), ('{{!}}}', '|}'), ('{{!}}', '|')): s = s.replace(u, v)
        s = re.sub(r'(?i)\{\{ *start box[^{}]*\}\}', '\n{|', re.sub(r'(?i)\{\{ *end box[^{}]*\}\}', '\n|}', re.sub(r'\$\$([^$\n]+)\$\$', r'{{stl|\1}}', s)))
        return x[0], WP.simplified(re.sub(r'-\{(?:[^{}]*?zh-(?:hans|cn):)?([^{};]*)[^{}]*\}-', r'\1', clean(s))).replace('茘', '荔')
    at_city = {}
    for l in d['lines']: at_city.setdefault('R' if l['kind'] == 'rail' else l['city'], set()).update(norm(S[i]['zh']) for i in l['st'])
    page, mates = {}, {}
    for l in d['lines']:
        b = None
        if l['kind'] == 'rail':         # the railways are longer or shorter than our line: every page must be there, and the stations have pages of their own
            bs = [body(t) for t in titles(l)]
            if bs and all(bs): b = '、'.join(x[0] for x in bs), '\n\n'.join(x[1] for x in bs)
        if not b:
            for t in titles(l):
                b = [body(p) for p in t.split('+')]
                b = ('、'.join(x[0] for x in b), '\n\n'.join(x[1] for x in b)) if all(b) else None
                if b and sum(norm(S[i]['zh']) in b[1] for i in l['st']) >= .6 * len(l['st']): break
                b = None
        if b: page[l['id']] = b; [mates.setdefault(t, set()).update(norm(S[i]['zh']) for i in l['st']) for t in b[0].split('、')]
    for l in d['lines']:
        if l['id'] not in page: continue
        b = page[l['id']]; good[l['id']] = 'zh.wikipedia: ' + b[0]; txt = b[1]
        m = [flat(x) for x in re.findall(r'\|\s*(?:status|状态|营运状态|状况)\s*=\s*([^\n]*)', txt) if re.search(BAD, x)]
        if m: signs['@' + l['id']] = m
        rows = re.findall(r'\n\|-(.*?)(?=\n\|-|\n\|\}|$)', txt, flags=re.S); prose = [x for r in re.split(r'\n', re.sub(r'\{\|.*?\n\|\}', '\n', txt, flags=re.S)) if not r.startswith(('|', '!')) for x in re.split(r'[。；]', flat(r))]
        Z = {i: named(norm(S[i]['zh']), '(?:地铁|火车)?站?', lambda t, m: not han(t, m.start() - 1) and not han(t, m.end())) for i in l['st']}
        loose = {i: named(norm(S[i]['zh']), '(?:[两三等]?站)?', lambda t, m: m[0][-1] == '站' or not han(t, m.start() - 1)) for i in l['st']}
        hits = {i: [] if l['kind'] == 'rail' or norm(S[i]['zh']) in txt else ['not named on the page of the line'] for i in l['st']}
        for r in rows:                  # the table of stations: a row belongs to the first of our stations that it names
            at = sorted((m.start(), i) for i, z in Z.items() for m in z(r)[:1])
            if not at: continue
            i = at[0][1]; cells = [c for x in r.split('\n') for c in re.split(r'\|\||!!', x)]; own = next((c for c in cells if Z[i](c)), '')
            if any(re.search(r"(?<!')''(?!')[^'\n]*$", own[:m.start()]) for m in Z[i](own)): hits[i].append('its name is in slanted letters: not open')
            if re.search(GREY, r.split('\n', 1)[0]) or re.search(GREY, own): hits[i].append('grey in the table')
            for c in cells:
                t = flat(re.sub(r'\{\{[^{}]*\}\}', '', c.split('|')[-1]))
                if c is not own and ('{{' in c or '[[' in c): continue      # about another line or place
                if len(t) < 40 and not re.search(r'线|口', t) and re.search(CLOSED + '|预留|建设中|在建|规划', t): hits[i].append(t)
        for s in prose:
            if len(s) > 900 or not re.search(CLOSED, s) or re.search(FINE, s): continue
            for i, z in loose.items():
                if any(abs(m.start() - w.start()) < 45 for m in z(s) for w in re.finditer(CLOSED, s)): hits[i].append(s[:160])
        for i, h in hits.items():
            if h: signs[f'{i}@{l["id"]}'] = list(dict.fromkeys(h))
        if l['kind'] != 'rail' or l['id'] in FULL:
            new, read = lacks(l, S, txt, today, at_city.get('R' if l['kind'] == 'rail' else l['city'], ()), set().union(*(mates[t] for t in b[0].split('、'))))
            for n, r in new.items(): signs[f'+{"R" if l["kind"] == "rail" else l["city"]}:{n}@{l["id"]}'] = ['in the table of the line, not in the app: ' + r]
            if not read: signs['?' + l['id']] = ['the tables on its page have too few of our stations: compare the stations by hand']
    for s in d['stations']:              # railway stations: their own page says it, in the box or the first lines
        if not s['id'].startswith('R:'): continue
        b = body(WP.simplified(s['zh']) + '站')
        if not b or '{{消歧义' in b[1] or re.search(r'(?i)disambig', b[1]): b = None
        h = []
        if b:
            head = b[1].split('\n==', 1)[0]
            h = [flat(x) for x in re.findall(r'\|\s*((?:status|状态|type)\s*=\s*[^\n]*)', head) if re.search(BAD + '|改建中|重建中|货运站|会让站|越行', x) and '客' not in x.split('=')[1]] + [flat(x) for x in re.findall(r'\|\s*((?:closed|关闭日期)\s*=[^\S\n]*\d[^\n]*)', head)]
            h += [flat(x)[:160] for x in re.split(r'[。；\n]', head) if not x.strip().startswith(('|', '{', '!')) and not re.search(FINE, x) and re.search(CLOSED + '|不办理客运|货运站', x)]
        if h:
            for x in s['lines']: signs[f'{s["id"]}@{x}'] = list(dict.fromkeys(signs.get(f'{s["id"]}@{x}', []) + h))
    return good, signs


def check(d=None, K=None, today=None, say=print):
    d, S, L = app(d); K = K or json.load(open(OUT)); today = today or datetime.date.today(); block, warn = [], []
    have = {f'{i}@{l["id"]}' for l in d['lines'] for i in l['st']} | set(L)
    for k, why in K['shut'].items():
        if k in have: block.append(f'{k} is in the app, but nobody can use it: {why}')
    for k, s in K['signs'].items():
        new = [x for x in s if x not in (K['answers'].get(k) or ['', []])[1]]
        if (k in have or k.lstrip('@?') in L or k[0] == '+') and new: block.append(f'{k} needs an answer: ' + ' // '.join(new)[:300])
    for k, on in K['events'].items():
        if on <= today.isoformat() and k not in K['answers']: block.append(f'news, is the app right? {k}')
    for k, on in K.get('again', {}).items():
        if on <= today.isoformat(): block.append(f'to be looked at again from {on}: {k}')
    for l in d['lines']:
        on = K['lines'].get(l['id'])
        if not on: block.append(f'{l["id"]} {l["name"]}: nobody has confirmed that it runs'); continue
        age = (today - datetime.date.fromisoformat(on[0])).days
        if age > MAXAGE: block.append(f'{l["id"]} {l["name"]}: last confirmed {age} days ago')
        elif age > SOON: warn.append(l['id'])
    say(f'{len(d["lines"])} lines, {len(have) - len(L)} stops: {len(block)} without proof' + (f'; {len(warn)} lines confirmed more than {SOON} days ago: run --fetch' if warn else ''))
    for b in block: say('  ' + b)
    return block


def unexplained(known):
    """differences from OpenStreetMap (update_known.json) that nobody gave a reason for"""
    ok = {k for w, ks in known.get('why', {}).items() if w.strip(' ?') for k in ks}
    return [k for c, fs in known['cities'].items() for f in fs for k in [' '.join(map(str, [c, *f]))] if k not in ok]


def keep(why, cities):
    """the reasons for a new record: gone differences dropped, new ones under "?" until somebody writes why"""
    now = {' '.join(map(str, [c, *f])) for c, fs in cities.items() for f in fs}
    out = {w: sorted(now & set(ks)) for w, ks in why.items() if w.strip(' ?')}; new = now - {k for ks in out.values() for k in ks}
    return {**({'?': sorted(new)} if new else {}), **{w: ks for w, ks in sorted(out.items()) if ks}}


def look_again(accept=False):
    """write what the downloaded pages say now into the register; accept: every line with a good page is confirmed as of the download"""
    good, signs = look(); K = json.load(open(OUT)) if os.path.exists(OUT) else dict(lines={}, signs={}, events={}, answers={}, shut={}, again={}); d, S, L = app(); P = json.load(open(PAGES))
    K['signs'] = dict(sorted(signs.items())); K['events'] = dict(sorted(events(P['text']).items()))
    if accept:
        for i, p in good.items(): K['lines'][i] = [P['on'], p]
    json.dump(K, open(OUT, 'w'), ensure_ascii=False, indent=0)
    print(len(good), 'lines with a page;', len(signs), 'signs;', 'no page:', ' '.join(l['id'] for l in d['lines'] if l['id'] not in good))


def main():
    a = sys.argv[1:]
    if '--fetch' in a: fetch()
    if '--fetch' in a or '--look' in a or '--accept' in a: look_again('--accept' in a)
    no = unexplained(json.load(open(KNOWN)))
    if no: print(f'{len(no)} known differences from OpenStreetMap without a reason (update_known.json, "why"):', *no[:20], sep='\n  ')
    sys.exit(1 if check() or no else 0)


if __name__ == '__main__': main()
