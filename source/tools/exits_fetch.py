"""Fetch station exit lists ("A: landmark, landmark") from Wikipedia station articles.
Hong Kong: every MTR station; Guangzhou/Shenzhen: interchange stations. Cache: exits_cache.json {station id: [[exit, text], ...]}."""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import coords_region as CR
B = CR.B
F = B + 'exits_cache.json'
cache = json.load(open(F)) if os.path.exists(F) else {}
def clean(s):
    s = re.sub(r'<ref[^>]*/>|<ref[^>]*>.*?</ref>', '', s)
    s = re.sub(r'\{\{[^{}]*\}\}', '', s); s = re.sub(r'\{\{[^{}]*\}\}', '', s)
    s = re.sub(r'\[\[(?:[^\]|]*\|)?([^\]]*)\]\]', r'\1', s)
    s = re.sub(r"'''?|<[^>]+>", '', s)
    return re.sub(r'\s+', ' ', s).strip(' :：-–,;')
def parse_exits(txt):
    m = re.search(r'^==+\s*(Entrances?\s*(?:and|/|&)\s*exits?|Exits?|Station exits|Entrances|Exits and entrances)\s*==+\s*$', txt, re.M | re.I)
    if not m: return []
    body = txt[m.end():]
    nxt = re.search(r'^==[^=]', body, re.M); body = body[:nxt.start()] if nxt else body
    out = []
    for line in body.split('\n'):
        mm = re.match(r"^[*#:]+\s*(?:'''|\[\[[^\]]*\|)?\s*(?:Exit\s*)?([A-Z]\d{0,2}[a-z]?(?:/[A-Z]?\d{1,2})?)\s*(?:'''|\]\])?\s*(?:\{\{[^}]*\}\}\s*)*[:：–-]\s*(.+)$", line.strip())
        if mm:
            t = clean(mm.group(2))
            if t: out.append([mm.group(1), t[:220]])
        else:
            # table rows:  | A || text
            mt = re.match(r"^\|\s*'*([A-Z]\d{0,2})'*\s*\|\|\s*(.+)$", line.strip())
            if mt:
                t = clean(mt.group(2).split('||')[0])
                if t: out.append([mt.group(1), t[:220]])
    if not out and '{|' in body:
        for row in body.split('|-')[1:]:
            cells = [c for c in re.split(r'\n\||\|\|', '\n' + row.split('|}')[0]) if c.strip()]
            cells = [c.split('|', 1)[1] if re.match(r'\s*(align|style|colspan|rowspan|width)', c) and '|' in c else c for c in cells]
            for i, c in enumerate(cells[:-1]):
                mm = re.match(r"^\s*'*(?:Exit\s*)?([A-Z]\d{0,2}[a-z]?)'*\s*$", clean(c))
                if mm:
                    t = clean(cells[i + 1])
                    if t and not re.match(r'^[A-Z]\d{0,2}$', t): out.append([mm.group(1), t[:220]])
                    break
    return out
def todo():
    data = json.load(open(B + 'data_region.json'))
    res = []
    for s in data['stations']:
        c = s['id'].split(':')[0]
        if c == 'HK' or (c in ('GZ', 'SZ', 'FS') and len(s['lines']) >= 2):
            sysn = {'HK': 'MTR', 'GZ': 'Guangzhou Metro', 'FS': 'Guangzhou Metro', 'SZ': 'Shenzhen Metro'}[c]
            opts = [o for o in [f"{s['en']} station ({sysn})", f"{s['en']} station"] ]
            ok = [k for k, v in CR.cache.items() if CR.ok(v) and k in opts]
            res.append((s['id'], ok + opts))
    return res
if __name__ == '__main__':
    for sid, opts in todo():
        if sid in cache: continue
        got = []
        for o in dict.fromkeys(opts):
            txt = CR.get(o)
            if txt and '{{coord' in txt.lower() or (txt and 'station' in txt.lower()):
                got = parse_exits(txt)
                if got: break
        cache[sid] = got
        json.dump(cache, open(F, 'w'), ensure_ascii=False)
        print(sid, len(got), flush=True)
    print('done')
