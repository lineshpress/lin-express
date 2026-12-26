"""Service notices: check notices.json before it ships.
  python3 source/tools/notices.py [path]     prints 'notices ok (N)', or each problem and exits 1.
Every notice needs real ids from the app's data, valid dates, English and Chinese text and an https source.
Expired notices are only warned about (remove them when the next notices are added), and so is one that has begun and
says "not in Lin Express yet": it has to go in the update that adds the stations."""
import glob, json, os, sys
from datetime import date, timedelta

KINDS = {'closure', 'opening', 'hours', 'other'}
OPEN_DAYS = 30          # a notice with no end date ('to' empty) shows for this many days
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')


def load_ids(root=ROOT):
    """(station id -> city code, line id -> city code, city codes) from the built-in data and every city download."""
    st, ln, ct = {}, {}, set()
    base = json.load(open(os.path.join(root, 'source', 'data_base.json'), encoding='utf-8'))
    ct.update(base.get('cities', {}))
    for d in [base] + [json.load(open(p, encoding='utf-8')) for p in sorted(glob.glob(os.path.join(root, 'packs', '*.json')))]:
        for s in d.get('stations', []):
            st[s['id']] = s.get('city')
            if s.get('city'):
                ct.add(s['city'])
        ln.update((l['id'], l.get('city')) for l in d.get('lines', []))
    return st, ln, ct


def _day(v):
    try:
        return date.fromisoformat(v) if isinstance(v, str) and len(v) == 10 else None
    except ValueError:
        return None


def validate(doc, stations, lines, cities, today):
    """Return (errors, warnings) for a notices document."""
    err, warn = [], []
    if not isinstance(doc, dict) or not isinstance(doc.get('notices'), list):
        return ['the file needs a "notices" list'], warn
    if not _day(doc.get('updated')):
        err.append('"updated" must be a date like 2026-12-21')
    seen = set()
    for i, n in enumerate(doc['notices']):
        if not isinstance(n, dict):
            err.append(f'notice {i + 1} is not an object'); continue
        nid = n.get('id') or f'#{i + 1}'
        e = lambda m: err.append(f'{nid}: {m}')
        if not n.get('id'):
            e('no id')
        elif nid in seen:
            e('duplicate id')
        seen.add(nid)
        a, b = _day(n.get('from')), n.get('to', '')
        if not a:
            e(f'bad "from" date {n.get("from")!r}')
        if b and not _day(b):
            e(f'bad "to" date {b!r}')
        elif a and b and _day(b) < a:
            e('"to" is before "from"')
        if n.get('kind') not in KINDS:
            e(f'kind must be one of {sorted(KINDS)}')
        for k in ('en', 'zh'):
            if not isinstance(n.get(k), str) or not n[k].strip():
                e(f'no {k} text')
        src = n.get('src')
        if not isinstance(src, str) or not src.startswith('https://') or len(src) < 12:
            e('"src" must be the https address the notice comes from')
        city = n.get('city')
        if city not in cities:
            e(f'unknown city {city!r}')
        for k in ('lines', 'stations'):
            if not isinstance(n.get(k, []), list):
                e(f'"{k}" must be a list')
        for lid in (n.get('lines') if isinstance(n.get('lines'), list) else []):
            if lid not in lines:
                e(f'unknown line {lid}')
            elif isinstance(lines, dict) and lines[lid] and lines[lid] != city:
                e(f'line {lid} is in {lines[lid]}, not {city}')
        for sid in (n.get('stations') if isinstance(n.get('stations'), list) else []):
            if sid not in stations:
                e(f'unknown station {sid}')
            elif stations[sid] != city:
                e(f'station {sid} is in {stations[sid]}, not {city}')
        end = _day(b) if b else (a + timedelta(days=OPEN_DAYS) if a else None)
        if end and end < today:
            warn.append(f'{nid}: expired on {end.isoformat()} (remove it)')
        elif a and a <= today and 'in Lin Express yet' in str(n.get('en')):
            warn.append(f'{nid}: says "not in Lin Express yet" and began on {a.isoformat()}: still true? (remove it once the app has it)')
    return err, warn


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'notices.json')
    try:
        doc = json.load(open(path, encoding='utf-8'))
    except (OSError, ValueError) as x:
        print(f'notices.json can\'t be read: {x}'); sys.exit(1)
    err, warn = validate(doc, *load_ids(), date.today())
    for w in warn:
        print('warning:', w)
    for x in err:
        print('PROBLEM:', x)
    if err:
        sys.exit(1)
    print(f'notices ok ({len(doc["notices"])})')


if __name__ == '__main__':
    main()
