"""The updates: their names and what changed (source/news.json, newest first). build.py puts them in the page and on the site (news.json).

A release is {"v": "1.1", "date": "2027-02-01", "big": true, "title": [en, zh], "cards": [...], "items": [...]}  something new to try: a page with pictures
          or {"v": "1.1.1", "date": "2027-02-03", "items": [["fixed", [en, zh]], ...]}                          fixes and small improvements: one line
Names: X.Y for a big one, X.Y.Z for a small one. card: pic (PICS below), h, p, and a button: go (GO below) with its text b. item: a tag (TAGS) and a text.
The last entry has no "v": the time before names.

source/first.json is the page for people who are new to the app ("New here?"), with the same cards. "for" is the last big update it was looked at for: every big one
needs a look, so the check stops until "for" says so.

  python3 source/tools/news.py                                       checks the list, prints "ok"
  python3 source/tools/news.py --named live-news.json live-sw.js sw.js   has a changed app got a new name? (ship.sh)
"""
import json, os, re, sys
SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
TAGS = ['new', 'better', 'fixed', 'maps']; GO = ['themes', 'settings', 'route', 'maps', 'lines', 'help', 'fb', 'guide', 'staff', 'plus']
# Pictures of the cards. [[ink]] = the drawing of a theme, ((car)) = an icon, {{English|中文}} = a text. Styled in looks.css (#npage .pc)
PICS = {
 'themes': '<div class="six">' + ''.join('<span class="tile" data-v="%s"><span class="art">[[%s]]</span></span>' % (k, k) for k in ('palace', 'market', 'porcelain', 'ink', 'cq', 'sz')) + '</div>',
 'lang': '<div class="lan"><span>English</span><span lang="zh">简体中文</span></div>',
 'guide': '<div class="gd" style="--l:#f0a050"><i><b>3</b>{{Train says toward|列车开往}} 海傍</i>{{Get off at:|下车站：}}<strong lang="zh">广州塔</strong>{{Canton Tower|}}</div>',
 'stops': '<div class="st"><div class="ln"><u></u><i class="on" style="--l:#f3d03e"><b>1</b></i><i style="--l:#80225f"><b>2</b></i><i style="--l:#f0a050"><b>3</b></i></div><strong>{{Chen Clan Academy 陈家祠|陈家祠}}</strong>{{from Tiyu Xilu 体育西路|从体育西路出发}}</div>',
 'back': '<div class="ct bk2"><span><b>{{Straight to Tiyu Xilu|直接回体育西路}}</b>{{1 trip, 8 min|1段行程，8分钟}}</span><span><b>{{Same stops in reverse|按相反顺序返回}}</b>{{3 trips, about 1 h 04 min|3段行程，约1小时4分钟}}</span></div>',
 'link': '<div class="ch"><span><b>{{Tiyu Xilu → Canton Tower|体育西路 → 广州塔}}</b><em>lineshpress.github.io/lin-express</em></span><span>{{Got it, thanks!|收到，谢谢！}}</span></div>',
 'sos': '<div class="so"><span>{{Police|报警}}<b>110</b></span><span>{{Ambulance|急救}}<b>120</b></span><span>{{Fire|火警}}<b>119</b></span></div>',
 'didi': '<div class="dd"><span>((car))<span><b>{{A DiDi is quicker: about 20 min|打车更快：约20分钟}}</b>{{Only 4 km away, but no direct train|只有 4 公里，但没有直达车}}</span></span><span><strong lang="zh">常平东站</strong><em>{{Copy|复制}}</em></span></div>',
 'staff': '<div class="sf"><strong lang="zh">请问，去 广州塔<br>怎么走？</strong>{{Excuse me, how do I get to Canton Tower?|}}</div>',
 'maps': '<div class="ct"><span>{{City or province|城市或省份}}</span><span>★ {{Guangzhou 广州|广州}}</span><span>{{Shanghai 上海|上海}}</span></div>',
}
def load(): return json.load(open(os.path.join(SRC, 'news.json')))
def key(v): return [int(x) for x in v.split('.')] + [0] * (3 - len(v.split('.')))
def first(): return json.load(open(os.path.join(SRC, 'first.json')))
def pair_(E, x, where):
    if not (isinstance(x, list) and len(x) == 2 and all(isinstance(s, str) and s.strip() for s in x)): E.append('%s: needs English and Chinese' % where); return
    if not re.search('[\u4e00-\u9fff]', x[1]): E.append('%s: the second text is not Chinese: %s' % (where, x[1]))
def card_(E, c, w):
    pair_(E, c.get('h'), w + ' card'); pair_(E, c.get('p'), w + ' card')
    if c.get('pic') not in PICS: E.append('%s: no such picture: %s' % (w, c.get('pic')))
    if 'go' in c:
        pair_(E, c.get('b'), w + ' button')
        if c['go'] not in GO: E.append('%s: go %s goes nowhere' % (w, c['go']))
def check_first(F, big):
    E = []; w = 'New here'
    if F.get('for') != big: E.append('source/first.json ("New here?") was last looked at for Beta %s. Is something in Beta %s worth telling new people? Change a card if so, then set "for" to "%s"' % (F.get('for'), big, big))
    for k in ('title', 'h', 'p'): pair_(E, F.get(k), w + ' ' + k)
    if not 4 <= len(F.get('cards', [])) <= 7: E.append(w + ': 4 to 7 cards, so that people read them')
    for c in F.get('cards', []): card_(E, c, w)
    return E
def check(L):
    E = []; pair = lambda x, where: pair_(E, x, where)
    R = [r for r in L if r.get('v')]
    if not R or not L[0].get('v'): E.append('the first entry needs a name')
    for r in R:
        w, v = 'Beta %s' % r['v'], r['v']; small = v.count('.') == 2
        if not re.fullmatch(r'\d+\.\d+(\.[1-9]\d*)?', v): E.append(w + ': not a name like 1.1 or 1.1.1'); continue
        if bool(r.get('big')) == small: E.append(w + ': X.Y is a big one ("big": true), X.Y.Z is not')
        if not re.fullmatch(r'20\d\d-[01]\d-[0-3]\d', r.get('date', '')): E.append(w + ': date like 2026-12-24')
        if not small or 'title' in r: pair(r.get('title'), w + ' title')
        if not small and not r.get('cards'): E.append(w + ': a big one needs cards')
        if small and not r.get('items'): E.append(w + ': needs items')
        for c in r.get('cards', []): card_(E, c, w)
        for i in r.get('items', []):
            if len(i) != 2 or i[0] not in TAGS: E.append('%s: tag is one of %s: %s' % (w, TAGS, i[0])); continue
            pair(i[1], w + ' item')
    ok = [r for r in R if re.fullmatch(r'\d+(\.\d+){1,2}', r['v'])]
    for a, b in zip(ok, ok[1:]):
        if key(a['v']) <= key(b['v']): E.append('order: Beta %s is above Beta %s' % (a['v'], b['v']))
        if a.get('date', '') < b.get('date', ''): E.append('date: Beta %s is older than Beta %s' % (a['v'], b['v']))
    for r in L:
        if not r.get('v'): pair(r.get('title'), 'before names'); pair(r.get('when'), 'before names'); pair(r.get('p'), 'before names')
    return E
def everything(): L = load(); return L, check(L) + check_first(first(), next((r['v'] for r in L if r.get('big')), ''))
def bundle():
    L, E = everything(); F = first()
    if E: sys.exit('source/news.json, source/first.json\n  ' + '\n  '.join(E))
    used = {c['pic'] for r in L + [F] for c in r.get('cards', [])}
    return {'list': L, 'first': F, 'pics': {k: PICS[k] for k in PICS if k in used}}
def named(live, livesw, sw):
    ver = lambda f: (re.search(r'lin-express-([0-9a-f]+)', open(f).read()) or [0, ''])[1]
    try: old = next((r['v'] for r in json.load(open(live)) if r.get('v')), '')
    except Exception: old = ''
    new = load()[0]['v']
    if ver(livesw) == ver(sw): print('nothing changed since Beta %s' % old if old else 'nothing changed'); return 0
    if not old or key(new) > key(old): print('this will be Beta %s (live: %s)' % (new, 'Beta ' + old if old else 'no name yet')); return 0
    print('The app changed, but it would still be called Beta %s (live: Beta %s). Add an entry on top of source/news.json and build again.' % (new, old)); return 1
if __name__ == '__main__':
    if sys.argv[1:2] == ['--named']: sys.exit(named(*sys.argv[2:5]))
    e = everything()[1]; print('\n'.join(e) or 'ok'); sys.exit(1 if e else 0)
