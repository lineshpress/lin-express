"""The Chinese for exits the app knows only in English (Guangdong and Hong Kong, exits_cache.json): what the exit sign says, from the
station's article in the Chinese Wikipedia, which copies the operator's signs exit by exit.
  python3 source/tools/exits_zh.py            reads the articles (kept in source/.cache/zhwiki.json) and writes source/exits_zh.json
  python3 source/tools/exits_zh.py --fresh    downloads them again: 50 articles a request, one request at a time (Wikipedia asks for that)
Guangdong in simplified characters, Hong Kong in its own. An exit whose street is not the one in the English list is left out: letters move.
+ in front: the article has only the sign, the English says more and stays behind it (lang.py)."""
import html, json, os, re, sys, time, urllib.error, urllib.parse, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lang import src, street
HAN = re.compile('[\u4e00-\u9fff]'); CACHE = src('.cache/zhwiki.json'); OUT = src('exits_zh.json')
SYS = {'GZ': '广州地铁|廣州地鐵|佛山地铁|佛山地鐵', 'SZ': '深圳地铁|深圳地鐵', 'HK': '港鐵|港铁|香港鐵路', 'FS': '佛山地铁|佛山地鐵'}
CITY = {'GZ': '广州|廣州|佛山', 'SZ': '深圳', 'HK': '香港|港鐵|港铁', 'FS': '佛山'}
ALSO = {'HK:尖沙咀': '尖東站', 'HK:尖東': '尖沙咀站'}      # joined underground: the app lists all exits at both, the articles only their own
# looked at by hand: the same exit though the street is spelled or described in another way ...
SAME = {'GZ:燕塘': 'B', 'SZ:老街': 'D E', 'SZ:会展中心': 'D', 'SZ:深大': 'K', 'SZ:赤湾': 'C', 'SZ:红岭': 'B', 'SZ:福民': 'D H', 'SZ:红岭北': 'D', 'SZ:孖岭': 'A2', 'SZ:国展': 'A D', 'SZ:松岗': 'D', 'SZ:粤海门': 'C', 'SZ:红岭南': 'E'}
NOT = {'GZ:大学城南': 'C D E F'}      # ... and the two lists have C, D and E, F the other way round: nobody knows which is right, so they stay as they are
HEAD = re.compile(r'^(==+)\s*[^=\n]*(?:出口|出入口)[^=\n]*==+[ \t]*$', re.M)
_t = open(src('lang/t2s.txt')).read().split('\n')[1]; _S = {}
for i in range(0, len(_t), 2): _S.setdefault(_t[i], _t[i + 1])
def simp(s): return ''.join(_S.get(c, c) for c in s)

# ---- reading an article
def section(w):
    m = HEAD.search(w)
    if not m: return ''
    b = w[m.end():]; n = re.search(r'^={2,%d}[^=]' % len(m[1]), b, re.M); return b[:n.start()] if n else b
def plain(b):
    """wikitext without links, notes and pictures; an exit sign becomes \\x01A1\\x02; the only | left are the table's and the exit templates'"""
    b = re.sub(r'<!--.*?-->|<ref[^>]*/>|<ref.*?</ref>', '', b, flags=re.S)
    b = re.sub(r'-\{([^{}]*)\}-', lambda m: re.sub(r'.*?zh-(?:hant|hk):([^;]*).*', r'\1', m[1]) if 'zh-' in m[1] else m[1].split('|')[-1], b)
    for _ in range(3): b = re.sub(r'\[\[(?:File|Image|文件|檔案|档案|圖像):(?:[^\[\]]|\[\[[^\[\]]*\]\])*\]\]', '', b, flags=re.I)
    b = re.sub(r'\[\[(?:[^\[\]|]*\|)?([^\[\]|]*)\]\]', r'\1', b); b = re.sub(r'\[https?://\S+ ?([^\]]*)\]', r'\1', b)
    def tpl(m):
        a = [x.strip() for x in m[1].split('|')]; n = a[0].lower(); pos = [x for x in a[1:] if '=' not in x]
        if re.search('出口$', a[0]): return '\x01%s\x02' % ''.join(pos[:2]) if pos and re.fullmatch(r'[A-Za-z]\d{0,2}|\d{1,2}[A-Z]?', ''.join(pos[:2])) else ''
        if n in ('nowrap', 'small', 'nobold', 'lang', 'link-en', 'tsl', 'le') and pos: return pos[-1] if n in ('nowrap', 'nobold', 'lang') else pos[0] if n != 'small' else ''
        if n == 'spml': return '、'.join(pos)
        return m[0].replace('{{', '\x03').replace('}}', '\x04') if re.match(r'GFM', a[0]) else ''
    for _ in range(4): b = re.sub(r'\{\{([^{}]*)\}\}', tpl, b)
    b = re.sub(r'<br\s*/?>|<hr\s*/?>|\n[*#:]+', '、', b); b = re.sub(r"<[^>]*>|'''?|__[A-Z]+__", '', b)
    return html.unescape(b)
GONE = re.compile(r'(已|暫|暂)?(未启用|未啟用|关闭|關閉|停用|未开|未開|興建中|兴建中|在建|规划|規劃|拆除|結業|结业)')
def items(s):
    s = re.sub(r'\x01[^\x02]*\x02', '', s); s = re.sub(r'[\x03\x04]', '', s); s = re.sub(r'\s+', ' ', s); s = re.sub(' ?／ ?', '／', s); out = []; cur = ''; d = 0
    for c in s + '、':
        d += (c in '（(') - (c in '）)')
        if c in '、，；;,' and d <= 0:
            cur = re.sub(r'^(?:可)?(?:通往|前往|往)|等地$|等$', '', cur.strip(' /。:：')); cur = re.sub(r'（([^（）()]*)\)', r'（\1）', cur); d = 0
            if cur and not GONE.search(cur) and not re.fullmatch(r'[A-Z]?\d{0,2}(出口|出入口|口)|[（(].*[）)]|.*站（[东南西北東]行）|公交站[:：].*|不适用|不適用|无|無|N/A|-+|—+', cur) and cur.lower() not in [x.lower() for x in out]: out.append(cur)
            cur = ''
        else: cur += c
    return out
def table(b):
    """the rows of the tables as lists of cells, with shared cells repeated"""
    rows = []
    for t in re.findall(r'\{\|(.*?)\n\|\}', b, re.S):
        hold = {}
        for r in re.split(r'\n\|-[^\n]*', '\n' + t.split('\n', 1)[-1]):
            cells = []
            for ln in r.split('\n'):
                if re.match(r'\s*[|!]', ln):
                    ln = ln.strip()
                    for c in re.split(r'\|\||!!' if ln[0] == '!' else r'\|\|', ln[1:]):
                        a, x = c.split('|', 1) if '|' in c and '\x01' not in c.split('|', 1)[0] else ('', c)
                        n = lambda k: int((re.search(k + r'\s*=\s*"?(\d+)', a) or [0, 1])[1]); cells.append([x.strip(), n('rowspan'), n('colspan'), ln[0] == '!'])
                elif ln.strip() and cells: cells[-1][0] += '、' + ln.strip()
            row = []; c = 0; q = list(cells)
            while q or c in hold:
                if c in hold:
                    x, h, n = hold[c]; row.append((x, h)); c += 1
                    if n > 1: hold[c - 1] = (x, h, n - 1)
                    else: del hold[c - 1]
                    continue
                x, rs, cs, h = q.pop(0)
                for _ in range(cs):
                    row.append((x, h))
                    if rs > 1: hold[c] = (x, h, rs - 1)
                    c += 1
            rows.append(row)
    return rows
def read(w):
    """{exit: (what the sign says, [places it leads to])}"""
    b = plain(section(w)); out = {}
    def add(l, sign, dest):
        s, d = out.get(l, ('', [])); out[l] = (s or sign, d + [x for x in dest if x not in d and x != (s or sign)])
    for t in re.findall(r'\x03(GFM[^\x03\x04]*)\x04', b):
        a = {k.strip(): v.strip() for k, _, v in (x.partition('=') for x in t.split('|')[1:])}
        if re.fullmatch(r'[A-Z]\d{0,2}', a.get('Exit', '')): add(a['Exit'], '、'.join(items(a.get('Sign', ''))), [] if a.get('Desttype') == 'bus' else items(a.get('Dest', '')))
    si = di = None
    for r in table(b):
        if any(re.search('目的地|指示|抵达|抵達', x) and '\x01' not in x for x, h in r):
            si = di = None
            for i, (x, _) in enumerate(r):
                if re.search('指示', x) and si is None: si = i
                elif re.search('目的地|抵达|抵達', x) and di is None: di = i
            continue
        first = min([i for i in (si, di) if i is not None], default=0)
        for l in dict.fromkeys(l for x, _ in r[:first] for l in re.findall(r'\x01([^\x02]+)\x02', x)):
            g = lambda i: items(r[i][0]) if i is not None and i < len(r) else []
            s, d = '、'.join(g(si)), g(di); add(l, s, [x for x in d if x != s])
    return out
def find(r, l):
    """exit l; where the app has B and the station signs B1 and B2 (or the app has B1/B2), those signs together"""
    if l in r: return r[l]
    ls = [x for x in l.split('/') if x in r] if '/' in l else sorted(x for x in r if re.fullmatch(l + r'\d', x)) if l.isalpha() else []
    if not ls: return None
    s = list(dict.fromkeys(y for x in ls for y in r[x][0].split('、') if y)); return '、'.join(s), list(dict.fromkeys(y for x in ls for y in r[x][1] if y not in s))
def near(a, b, km=2.5): return b is None or ((a[0] - b[0]) * 111) ** 2 + ((a[1] - b[1]) * 102) ** 2 < km * km      # Chinese map positions are off by up to 0.7 km
def line(sign, dest, cap=48):
    out = []
    for x in [y for y in sign.split('、') if y] + dest:
        if x in out: continue
        if out and len('、'.join(out + [x])) > cap: break
        out.append(x)
    return '、'.join(out)

# ---- is it the same exit?
def zh_streets(t):
    from pypinyin import lazy_pinyin
    r = set()
    for x in re.split('、', t):
        x = re.sub(r'（.*?）|\(.*?\)', '', x); x = re.sub(r'[东南西北]{0,2}[侧邊边面]$', '', x)
        if re.search('(路|街|大道|道|巷)$', x): r.add(''.join(lazy_pinyin(x)))
    return r
WORDS = ((r'\b3th\b', '3rd'), (r'\b7th\b', 'qi'), (r'\b8th\b', 'ba'), (r'\b9th\b', 'jiu'), (r'\b10th\b', 'shi'), ('cross road', 'heng lu'), ('new road', 'xin malu'), ('straight street', 'zhi jie'), ('airport road', 'jichang lu'), ('central ring', 'zhonghuan'),
         ('central (north|south) street', r'zhongxin \1 dajie'), ('road center', 'zhongxin road'))
_r = {}
for k, l in json.load(open(src('exits_osm.json'))).items():
    for e in l if k[:3] == 'HK:' else []:
        m = re.match(r'([\u4e00-\u9fff]+) ([A-Z].*)', e[2])
        if m: _r.setdefault(m[2].lower().replace('’', "'"), []).append(m[1])
HKROADS = {k: max(set(v), key=v.count) for k, v in _r.items()}
def keep_en(en, sign, dest):
    """the English says more than the Chinese: the article has only the sign, which can be the same for several exits"""
    return not dest and not (re.fullmatch(r'(north|south|east|west)(-(east|west))?', en) or len(re.split('[,;:]', en)) == 1 and same_exit(en, sign) is True)
def same_exit(en, zh, city=''):
    """True: a street in both; False: streets in both and none the same; None: nothing to compare"""
    if city == 'HK':
        e = {HKROADS[x] for x in (re.sub(r'\(.*?\)', '', x).strip().lower().replace('’', "'") for x in re.split('[,;:/]', en)) if x in HKROADS}
        z = {x for x in (re.sub('（.*?）', '', x).strip() for x in zh.split('、')) if x in HKROADS.values() or x == zh.split('、')[0] and re.fullmatch('[\u4e00-\u9fff]{1,5}[街道路徑里]', x)}; return bool(e & z) if e and z else None
    for a, b in WORDS: en = re.sub(a, b, en, flags=re.I)
    e = {s for s in (street(x) for x in re.split(r'[,:;]', en)) if re.search('(lu|jie|dadao|dao|xiang)$', s)}; z = zh_streets(simp(zh))
    return any(a[:7] == b[:7] or (sorted(a) == sorted(b) and a[:4] == b[:4]) for a in e for b in z) if e and z else None

# ---- downloading
def pages(titles, C):
    todo = [t for t in dict.fromkeys(titles) if t not in C]
    for i in range(0, len(todo), 50):
        part = todo[i:i + 50]; q = {'action': 'query', 'titles': '|'.join(part), 'prop': 'revisions|coordinates', 'colimit': 'max', 'rvprop': 'content', 'rvslots': 'main', 'redirects': 1, 'converttitles': 1, 'format': 'json', 'formatversion': 2, 'maxlag': 5}
        for n in range(6):
            try:
                d = json.load(urllib.request.urlopen(urllib.request.Request('https://zh.wikipedia.org/w/api.php', data=urllib.parse.urlencode(q).encode(), headers={'User-Agent': 'metro-data-script/1.0 (offline transit guide)'}), timeout=90))
                if 'query' in d: break
                time.sleep(20)
            except urllib.error.HTTPError as e:
                if e.code not in (429, 503): raise
                time.sleep(min(int(e.headers.get('Retry-After') or 0) or 60 * (n + 1), 300) + 2)
        else: sys.exit('Wikipedia keeps refusing; try again later')
        d = d['query']; step = {x['from']: x['to'] for k in ('normalized', 'converted', 'redirects') for x in d.get(k, []) if x['from'] != x['to']}
        by = {p['title']: [((p.get('revisions') or [{}])[0].get('slots', {}).get('main', {}).get('content')) or '', [[c['lat'], c['lon']] for c in p.get('coordinates', [])[:1]]] for p in d['pages']}
        for t in part:
            u = t
            for _ in range(6): u = step.get(u, u)
            C[t] = by.get(u, ['', []])
        time.sleep(8)
def good(c, p, ll):
    w, at = p; return near(ll, at[0] if at else None) and len(w) > 2000 and bool(re.search(SYS[c], w[:4000])) and bool(HEAD.search(w))
def articles(want, C, LL):
    """{station: article}; a name shared with other cities leads to a list, whose line for this city is followed"""
    first = {k: zh + '站' for k, zh in want.items()}; pages(first.values(), C); got = {}; more = {}
    for k, t in first.items():
        c = k.split(':')[0]
        if good(c, C[t], LL[k]): got[k] = C[t][0]
        else: more[k] = list(dict.fromkeys(l for ln in C[t][0].split('\n') if re.search(CITY[c] + '|' + SYS[c], ln) for l in re.findall(r'\[\[([^\]|#]+)', ln) if '站' in l))[:5] + ['%s站 (%s)' % (want[k], {'GZ': '广州', 'SZ': '深圳', 'HK': '香港', 'FS': '佛山'}[c])]
    pages([x for l in more.values() for x in l], C)
    for k, l in more.items():
        g = [x for x in l if good(k.split(':')[0], C[x], LL[k])]
        if g: got[k] = C[g[0]][0]
    pages(ALSO.values(), C)
    return got
def main():
    ex = json.load(open(src('data_base.json')))['exits']; ST = {s['id']: s for s in json.load(open(src('data_base.json')))['stations']}
    want = {k: ST[k].get('zh') or k.split(':')[1] for k, l in ex.items() if k.split(':')[0] in SYS and any(e[1] and not HAN.search(e[1]) and e[1][0] != '(' for e in l)}
    C = json.load(open(CACHE)) if os.path.exists(CACHE) and '--fresh' not in sys.argv else {}
    A = articles(want, C, {k: ST[k]['ll'] for k in want}); json.dump(C, open(CACHE, 'w'), ensure_ascii=False); out = {}; no = []; moved = []; n = 0
    for k in want:
        r = read(A[k]) if k in A else {}
        if k in ALSO: r = {**read(C[ALSO[k]][0]), **r}
        for l, en in [(e[0], e[1]) for e in ex[k] if e[1] and not HAN.search(e[1]) and e[1][0] != '(']:
            n += 1; f = find(r, l); zh = line(*f) if f else ''
            if k[:3] != 'HK:': zh = simp(zh)
            if not HAN.search(zh): no.append((k, l, en[:60])); continue
            if l in NOT.get(k, '').split() or l not in SAME.get(k, '').split() and same_exit(en, '、'.join([f[0]] + f[1]), k.split(':')[0]) is False: moved.append((k, l, en[:60], zh)); continue
            out.setdefault(k, {})[l] = ('+' if keep_en(en, f[0], f[1]) else '') + zh
    json.dump(out, open(OUT, 'w'), ensure_ascii=False, indent=0, sort_keys=True)
    for k in want:
        if k not in A: print('NO ARTICLE', k)
    print('%d exits, %d in Chinese, %d not in the article, %d on another street' % (n, sum(map(len, out.values())), len(no), len(moved)))
    if '-v' in sys.argv:
        for x in no: print('NOT THERE', *x)
        for x in moved: print('OTHER STREET', *x)
if __name__ == '__main__': main()
