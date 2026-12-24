"""Languages: the English text in the app is the key, source/lang/<code>.json holds the translations.

  python3 source/tools/lang.py            what still needs translating (Chinese)
  python3 source/tools/lang.py --check    prints "ok", or what is missing, left over or doesn't match

Where text comes from:
  code   T`Ride ${n} stops`  Tk('{0} stops',n)  Td('text')  Tt('text')   in source/template.html  -> "Ride {0} stops"
  page   every block of text (and aria-label, placeholder, title) in the page itself
  data   notes, tips, payment text, line names ... in source/data_base.json and packs/*.json
In a translation "=" means "the same as the English". PATTERNS turn usual wordings into Chinese, so a new city needs no new entry.
build.py calls bundle() and puts the result in the page.
"""
import glob, json, os, re, sys
from html.parser import HTMLParser
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.join(HERE, '..'); ROOT = os.path.join(SRC, '..')
def src(p): return os.path.join(SRC, p)
ws = lambda s: re.sub(r'\s+', ' ', s).strip()

# ---------- text in the code ----------
def scan(js):
    """T`...` templates, nested ones too, as keys with {0} {1} ... for the parts filled in; Tk('...') and Td('...') literals."""
    keys = set()
    def template(i):                       # i just after the opening backtick; returns (key, index after the closing one)
        out, n = '', 0
        while js[i] != '`':
            if js[i] == '\\': out += {'n': '\n'}.get(js[i + 1], js[i + 1]); i += 2
            elif js.startswith('${', i): out += '{%d}' % n; n += 1; i = expr(i + 2)
            else: out += js[i]; i += 1
        return out, i + 1
    def expr(i, top=False):                # code up to the matching } (or the end)
        depth = 0
        while i < len(js):
            c = js[i]
            if js.startswith('//', i) and js[i - 1] in ' \n;\t}': i = js.find('\n', i) if '\n' in js[i:] else len(js); continue
            if js.startswith('/*', i): i = js.index('*/', i) + 2; continue
            if c == '/' and re.search(r'[(=,:!&|?{};\n]\s*$', js[max(0, i - 3):i]):   # a regular expression
                m = re.match(r'/(?:\\.|\[(?:\\.|[^\]\\\n])*\]|[^/\\\n\[])+/[a-z]*', js[i:])
                if m: i += m.end(); continue
            if c in '\'"':
                m = re.match(r"'(?:\\.|[^'\\\n])*'|\"(?:\\.|[^\"\\\n])*\"", js[i:]); s = m[0]
                if re.search(r'\bT[kdt]\($', js[max(0, i - 4):i]): keys.add(re.sub(r'\\(.)', r'\1', s[1:-1]))
                i += len(s); continue
            if c == '`':
                tagged = re.search(r'(?<![\w$.])T$', js[max(0, i - 2):i]); k, i = template(i + 1)
                if tagged: keys.add(k)
                continue
            if c == '{': depth += 1
            if c == '}':
                if depth == 0 and not top: return i + 1
                depth -= 1
            i += 1
        return i
    expr(0, True); return keys
# words put together in the code: Tk(n===1?`{0} ${w}`:`{0} ${w}s`)
EXTRA = ['Guangzhou/Foshan metro', 'Shenzhen metro', 'Dongguan metro', 'MTR', 'Light Rail', 'Hong Kong tram', 'Macau LRT', 'tram', 'train', 'ferry', 'bridge bus', 'Macau bus', ' (Lines 18/22 cost more)',   # fareText
         '{0} m', '{0} km', 'Home', 'Hotel', 'Work', 'Other',
         '{0} stop', '{0} stops', '{0} change', '{0} changes', '{0} line', '{0} lines', '{0} trip', '{0} trips'] + 'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split() + \
        ['north', 'south', 'east', 'west', 'north-east', 'north-west', 'south-east', 'south-west']
def code_keys(tpl):
    body = tpl.replace('/*DATA*/', '').replace('/*ZH*/', ''); keys = set(EXTRA)
    for m in re.finditer(r'<script>(.*?)</script>', body, re.S): keys |= scan(m[1])
    return keys

# ---------- text in the page: the same rule as LG.page() in template.html ----------
VOID = {'input', 'br', 'img', 'meta', 'link', 'circle', 'path', 'rect'}
class Page(HTMLParser):
    def __init__(s): super().__init__(convert_charrefs=False); s.root = s.cur = {'t': 'root', 'a': {}, 'k': [], 'p': None}
    def handle_starttag(s, t, a):
        n = {'t': t, 'a': dict(a), 'k': [], 'p': s.cur, 'raw': s.get_starttag_text()}; s.cur['k'].append(n)
        if t not in VOID: s.cur = n
    def handle_startendtag(s, t, a): s.cur['k'].append({'t': t, 'a': dict(a), 'k': [], 'p': s.cur, 'raw': s.get_starttag_text(), 'self': 1})
    def handle_endtag(s, t):
        if t not in VOID and s.cur['p']: s.cur = s.cur['p']
    def handle_data(s, d): s.cur['k'].append(d)
    def handle_entityref(s, n): s.handle_data('&%s;' % n)
    def handle_charref(s, n): s.handle_data('&#%s;' % n)
def inner(n):
    out = ''
    for k in n['k']:
        if isinstance(k, str): out += re.sub(r'&(?![a-z#]+;)', '&amp;', k)
        else: out += re.sub(r'\s*/?>$', '>', k['raw']) + ('' if k['t'] in VOID else inner(k) + '</%s>' % k['t'])
    return out
def page_keys(tpl):
    body = re.sub(r'<script.*?</script>|<div id="intro".*?\n</div>\n', '', tpl[tpl.index('<body>'):], flags=re.S); p = Page(); p.feed(body); keys = set()
    def walk(n):
        if n['a'].get('lang') == 'zh': return
        for a in ('aria-label', 'placeholder', 'title', 'alt'):
            if re.search('[A-Za-z]', n['a'].get(a) or ''): keys.add(n['a'][a])
        if any(isinstance(k, str) and re.search('[A-Za-z]', k) for k in n['k']): keys.add(ws(inner(n))); return
        for k in n['k']:
            if not isinstance(k, str): walk(k)
    walk(p.root); return {k for k in keys if k != 'Lin Express<small lang="zh">中国地铁与火车</small>'}

# ---------- text in the data ----------
def packs(): return [json.load(open(f)) for f in sorted(glob.glob(os.path.join(ROOT, 'packs', '*.json')))]
def data_keys():
    base = json.load(open(src('data_base.json'))); K = {}
    def add(kind, v):
        if v and isinstance(v, str) and re.search('[A-Za-z]', v): K.setdefault(kind, set()).add(v)
    for d in [base] + packs():
        for l in d['lines']: add('note', l.get('note')); l['kind'] in ('rail', 'bus') and add('rail', l['name'])
        for k in d['links']: add('link', k[4] if len(k) > 4 else '')
        for p in d['places']: add('tip', p[5] if len(p) > 5 else '')
        m = d.get('meta') or {}
        add('pay', m.get('pay')); add('sys', m.get('sys')); add('map', (m.get('map') or {}).get('note'))
        for v in (m.get('tips') or {}).values(): add('tip', v)
        for v in (m.get('farenote') or {}).values(): add('fare', v)
        for x in m.get('pop') or []: add('pop', x[2])
    for x in base['packs']['rail'].values(): add('note', x.get('note'))
    for c in base['packs'].get('gaps', {}).values():
        for g in c: add('gap', g['t'])
    return K

# ---------- usual wordings ----------
def names():
    """English -> Chinese for cities, stations and places (used by the patterns below)."""
    base = json.load(open(src('data_base.json'))); N = {}
    ds = [base] + packs()
    for d in ds:
        for p in d['places']: N.setdefault(p[0], p[1])
    for d in ds:
        for s in d['stations']: N[s['en']] = s['zh']
    for d in ds:                                            # a trip in a city means that city's own station (Liziba is in Chongqing and in Huai'an)
        own = {s['en']: s['zh'] for s in d['stations']}; d.get('meta') and [N.__setitem__((x[2], n), own[n]) for x in (d['meta'].get('pop') or []) for n in x[2].split(' → ') if n in own]
    for d in ds:
        for k, v in d.get('cities', {}).items(): N[v[0]] = v[1]
    for v in base['packs']['cities'].values(): N[v['en']] = v['zh']
    return N
EXTRA_NAMES = {'Suishen': '穗深', 'Ürümqi': '乌鲁木齐', 'Tibet': '西藏', 'Qinghai': '青海'}
def pattern(kind, s, N):
    n = lambda x: EXTRA_NAMES.get(x) or N.get(x) or N.get(x.replace('’', "'")) or N.get(x.replace("'", '’'))
    if kind == 'pop':
        a = [N.get((s, x.strip())) or n(x.strip()) for x in s.split('→')]; return ' → '.join(a) if all(a) else None
    if kind == 'sys':
        m = re.match(r'(.+) (Metro|metro|Subway|Rail Transit|Tram)$', s); c = m and n(m[1])
        return c and c + {'Tram': '有轨电车', 'Rail Transit': '轨道交通'}.get(m[2], '地铁')
    if kind == 'map':
        m = re.match(r'(.+?) (metro|tram|rail transit|subway|metro and tram) map in the official style, drawn by the Rail Map Painter community \(railmapgen/rmp-gallery, GPL-3\.0\) — updated (\w+) (\d{4})\.$', s, re.I)
        c = m and n(m[1]); mo = 'January February March April May June July August September October November December'.split()
        return c and '%s线路图（官方风格），由 Rail Map Painter 社区绘制（railmapgen/rmp-gallery，GPL-3.0），%s年%d月更新。' % (c, m[4], mo.index(m[3]) + 1)
    if kind == 'pay':
        m = re.match(r'In Alipay or WeChat search <b>([^<]+)</b> for the (.+?) ride code \(乘车码\)\. Ticket machines sell single tickets(?:, and the (\S+) card works too)?\.$', s)
        return m and '在支付宝或微信搜索<b>%s</b>，领取乘车码。售票机出售单程票%s。' % (m[1], '，也可以刷%s' % (m[3] if m[3].endswith('卡') else m[3] + '卡') if m[3] else '')
    if kind == 'note':
        m = re.match(r'Some Line (\S+) trains run to .+ \((.+)\), others along the main line: check the 往 sign\.$', s)
        return m and '部分%s号线列车开往%s，其他列车走主线：请看“往”字指示牌。' % (m[1], m[2])
    if kind == 'rail':
        m = re.match(r'(.+?) (?:(intercity|high-speed) )?(rail|railway|intercity)$', s); a = m and [n(x) for x in re.split(r' ?– ?', m[1])]
        return '%s%s' % ('—'.join(a), {'intercity': '城际铁路', 'high-speed': '高铁'}.get(m[2] or m[3], '铁路')) if a and all(a) else None

def load(code): return {k: v for k, v in json.load(open(src('lang/%s.json' % code))).items() if not k.startswith('_')}
def collect():
    tpl = open(src('template.html')).read(); K = {'code': code_keys(tpl), 'page': page_keys(tpl)}; K.update(data_keys()); return K
def t2s(text):
    """Pairs of traditional and simplified characters for the names in the app, so that 铜锣湾 finds 銅鑼灣."""
    t = open(src('lang/t2s.txt')).read().split('\n')[1]; used = set(text) | set(''.join(json.dumps(p['stations'], ensure_ascii=False) for p in packs()))
    return ''.join(t[i] + t[i + 1] for i in range(0, len(t), 2) if t[i] in used or t[i + 1] in used)   # and what somebody in Hong Kong types for a mainland name: 廣州

# exits: the Chinese for what the app has only in English: what the exit sign says (exits_zh.py). Where that isn't known, a street only when the OpenStreetMap entrance with the same letter is on
# that same street; and the best-known landmarks. The English stays after it, so nothing is lost.
LAND = {'Times Square': '時代廣場', 'Lan Kwai Fong': '蘭桂坊', 'IFC Mall': '國際金融中心商場', 'Ngong Ping 360': '昂坪360', 'Pacific Place': '太古廣場', 'Admiralty Centre': '海富中心',
        'HK Macau Ferry Terminal': '港澳碼頭', 'Shun Tak Centre': '信德中心', 'Taxi stand': '的士站', 'Kowloon Park': '九龍公園', 'Langham Place': '朗豪坊', 'Harbour City': '海港城', 'Statue Square': '皇后像廣場',
        'Festival Walk': '又一城', 'New Town Plaza': '新城市廣場', 'Victoria Park': '維多利亞公園', 'Hong Kong Central Library': '香港中央圖書館', 'Hong Kong Park': '香港公園', 'Ladies Market': '女人街', 'Mong Kok Computer Centre': '旺角電腦中心',
        'Canton Fair Complex Area A': '广交会展馆A区', 'Canton Fair Complex Area B': '广交会展馆B区', 'Canton Fair Complex Area C': '广交会展馆C区', 'bus terminal': '巴士总站'}
NUM = dict(zip('1st 2nd 3rd 4th 5th 6th'.split(), 'yi er san si wu liu'.split()))
def street(x):
    x = re.sub(r'\(.*?\)|（.*?）|^(north|south|east|west)(ern)? side of ', '', x.lower().replace('’', "'")); x = re.sub(r'\b(\d(?:st|nd|rd|th))\b', lambda m: NUM.get(m[1], m[1]), x)
    for a, b in (('road', 'lu'), ('street', 'jie'), ('avenue', 'dadao'), ('boulevard', 'dadao'), ('middle', 'zhong'), ('central', 'zhong'), ('east', 'dong'), ('west', 'xi'), ('south', 'nan'), ('north', 'bei')): x = re.sub(r'\b%s\b' % a, b, x)
    return re.sub(r"[^a-z]", '', x)
def exit_streets():
    base = json.load(open(src('data_base.json'))); osm = json.load(open(src('exits_osm.json'))); out = {}; sign = json.load(open(src('exits_zh.json')))
    for sid, ex in base['exits'].items():
        o = {e[0]: e for e in osm.get(sid, []) if e[2]}
        for e in ex:
            if re.search('[\u4e00-\u9fff]', e[1]) or e[1].startswith('('): continue
            z = sign.get(sid, {}).get(e[0])
            if z: out.setdefault(sid, {})[e[0]] = z[1:] + ' ' + e[1] if z[0] == '+' else z; continue
            zh, m = [], o.get(e[0]); first = re.split(r'[,:]', e[1])[0]
            if m:
                name = re.match(r'[^A-Za-z]+', m[2])[0].strip() if re.match(r'[^A-Za-z]+', m[2]) else ''; latin = m[2][len(name):].strip() or m[3]
                a, b = street(first), street(latin)
                # "Jiangnan Avenue South" and "Jiangnan Nan Dadao" are one street: same letters, whatever the order of the direction
                if name and a and (a == b or (sorted(a) == sorted(b) and a[:4] == b[:4])): zh.append(name)
            zh += [v for k, v in LAND.items() if re.search(r'\b%s\b' % re.escape(k), e[1])]
            if zh: out.setdefault(sid, {})[e[0]] = '、'.join(zh) + ' ' + e[1]
    return out
def bundle(code='zh'):
    K, Z, N = collect(), load(code), names(); d = {}
    for kind, ks in K.items():
        for k in ks:
            v = Z.get(k) or pattern(kind, k, N)
            if v and v != '=': d[k] = v
            elif v == '=': d[k] = k
    return {'d': dict(sorted(d.items())), 'x': exit_streets()}, K, Z
def check():
    b, K, Z = bundle(); d = b['d']; allk = set().union(*K.values()); bad = []
    for kind in K:
        for k in sorted(K[kind] - set(d)): bad.append('MISSING %s: %s' % (kind, k))
    for k in sorted(set(Z) - allk): bad.append('LEFT OVER: %s' % k)
    drop = set(json.load(open(src('lang/zh.json'))).get('_drops', []))
    ph = lambda s: sorted(set(re.findall(r'\{\d+\}', s))); tags = lambda s: sorted(re.findall(r'</?[a-z][^>]*>', s))
    for k, v in d.items():
        if ph(k) != ph(v) and k not in drop: bad.append('PLACEHOLDERS: %s -> %s' % (k, v))
        for t in set(re.findall(r'<(a|button|input|i|b|span)\b', v)):
            if len(re.findall('<%s\\b' % t, v)) != v.count('</%s>' % t) and t != 'input': bad.append('TAGS: %s -> %s' % (k, v))
        if [t for t in tags(k) if t.startswith('<a ')] != [t for t in tags(v) if t.startswith('<a ')]: bad.append('LINKS: %s' % k)
    return bad
if __name__ == '__main__':
    bad = check()
    if '--check' in sys.argv: print('\n'.join(bad[:40]) + ('\n... %d in all' % len(bad) if len(bad) > 40 else '') if bad else 'ok'); sys.exit(1 if bad else 0)
    print(json.dumps({k: [b.split(': ', 1)[1] for b in bad if b.startswith('MISSING %s:' % k)] for k in collect()}, ensure_ascii=False, indent=1))
