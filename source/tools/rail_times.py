"""What the trains really take: reads the public timetable pages of trains.ctrip.com (allowed by its robots.txt), one page every two seconds.

  python3 source/tools/rail_times.py guangzhou-liuzhou ...     print the trains between two cities
  python3 source/tools/rail_times.py --save                    everything read so far -> source/rail_times.json
  as a module: trains('guangzhou', 'liuzhou') -> [{'no','from','to','min','fare'}]

Pages are kept in source/.cache/ctrip/ for 20 days. The app's train times come from rail_times.json (rail_cn.py: clock).
A city's name in the address is its pinyin (xian, haerbin, huhehaote); a few cities have no page of their own: try a town or station
close by (xuzhou-yanchengbei, beijing-baiyangdian for Xiong'an), the page shows every station around.
"""
import html, os, re, sys, time, urllib.error, urllib.request
CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '.cache', 'ctrip')
UA = 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/130 Safari/537.36'
ROW = re.compile(r'(\d\d:\d\d) (\S+) (?:(\d+)时)?(?:(\d+)分)? ([A-Z]?\d+) (\d\d:\d\d)(?: \+ ?\d+天?)? (\S+) (.*?)(?=\d\d:\d\d \S+ (?:\d+时)?(?:\d+分)? [A-Z]?\d+ \d\d:\d\d|$)')
_last = [0]


def page(a, b, kind='gaotie'):
    os.makedirs(CACHE, exist_ok=True); f = os.path.join(CACHE, f'{a}-{b}-{kind}.html')
    if os.path.exists(f) and time.time() - os.path.getmtime(f) < 20 * 86400: return open(f).read()
    time.sleep(max(0, 2 - (time.time() - _last[0])))
    for n in range(4):
        try:
            x = urllib.request.urlopen(urllib.request.Request(f'https://trains.ctrip.com/TrainBooking/{a}-{b}/{kind}/', headers={'User-Agent': UA, 'Accept-Language': 'zh-CN'}), timeout=40).read().decode('utf-8', 'ignore'); break
        except urllib.error.HTTPError as e: x = f'HTTP {e.code}'; break
        except Exception as e:      # the connection was cut: again, a little later
            if n == 3: raise
            time.sleep(5 * (n + 1))
    _last[0] = time.time()
    x = re.sub(r'<script.*?</script>|<style.*?</style>', '', x, flags=re.S); x = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', x)))
    open(f, 'w').write(x); return x


def trains(a, b, kind='gaotie'):
    out = []
    for m in ROW.finditer(page(a, b, kind).split('中转方案推荐')[0]):      # after that: journeys with a change
        p = re.search(r'二等座 ([\d.]+)', m[8]); out.append(dict(no=m[5], at=m[1], **{'from': m[2]}, to=m[7], min=int(m[3] or 0) * 60 + int(m[4] or 0), fare=float(p[1]) if p else None))
    return out


def fast(T): return [x for x in T if x['no'][0] in 'GDCS'] or T


def usual(T):
    """the time to go by: a third of the trains are this quick or quicker. (The very fastest leave a few times a day; the
    slowest stop everywhere: Beijing to Shanghai is 4 h 18 to 7 h 47, and this says 4 h 54.)"""
    t = sorted(x['min'] for x in fast(T)); return t[int(len(t) * .3)] if t else None


def save():
    """every train on the pages read so far, between two stations of the app -> source/rail_times.json"""
    import json
    here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here); import region_lines as RL
    D = {}
    for f in sorted(os.listdir(CACHE)):
        a, b, k = re.match(r'(.*)-(.*)-(\w+)\.html', f).groups()
        for x in trains(a, b, k):
            p = (x['from'].replace('九龙', '九龍'), x['to'].replace('九龙', '九龍'))
            if p[0] in RL.R and p[1] in RL.R: D.setdefault(p, {})[x['no'], x['at']] = x
    out = {}
    for (a, b), L in sorted(D.items()):
        L = fast(list(L.values())); t = sorted(x['min'] for x in L); f = sorted(x['fare'] for x in L if x['fare'])
        out[f'{a}-{b}'] = [len(L), t[0], usual(L), t[-1], round(f[len(f) // 2]) if f else 0]
    F = os.path.join(here, '..', 'rail_times.json')
    head = '{"what": "trains a day, then minutes on board: fastest, usual, slowest; then the 2nd class fare", "from": "trains.ctrip.com", "read": "%s", "pairs": {\n' % time.strftime('%Y-%m-%d')
    open(F, 'w').write(head + ',\n'.join(json.dumps(k, ensure_ascii=False) + ': ' + json.dumps(v) for k, v in out.items()) + '\n}}\n'); print(len(out), 'pairs of stations saved')


if __name__ == '__main__':
    if sys.argv[1:] == ['--save']: save(); sys.exit()
    for q in sys.argv[1:]:
        T = trains(*q.split('-')); by = {}
        for x in T: by.setdefault((x['from'], x['to']), []).append(x)
        m = re.search(r'共 (\d+) 车次', page(*q.split('-')))
        print(q, len(T), 'trains, page says', m[1] if m else '?')
        for (a, b), L in sorted(by.items(), key=lambda x: -len(x[1])): print(f'   {a} {b}: {len(L)} x, {min(x["min"] for x in L)}-{max(x["min"] for x in L)}, usual {usual(L)}, fare {sorted(x["fare"] or 0 for x in L)[len(L)//2]}')
