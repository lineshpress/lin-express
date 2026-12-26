"""Tests for the service notices validator (notices.py).
  python3 source/tools/test_notices.py      (prints ok)"""
import os, sys, json
from datetime import date
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from notices import validate, load_ids

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
IDS = ({'GZ:体育西路': 'GZ', 'GZ:公园前': 'GZ', 'SZ:罗湖': 'SZ'}, {'GZ1'}, {'GZ', 'SZ'})
TODAY = date(2027, 1, 8)


def good(**kw):
    n = dict(id='gz1-x', **{'from': '2027-01-10'}, to='2027-01-15', city='GZ', lines=['GZ1'], stations=['GZ:公园前'],
             kind='closure', en='Gongyuanqian closed.', zh='公园前站封闭。', src='https://example.org/a')
    n.update(kw)
    return n


def run(*ns, doc=None):
    return validate(doc if doc is not None else {'updated': '2026-12-21', 'notices': list(ns)}, *IDS, TODAY)


def errs(*ns, **kw):
    return run(*ns, **kw)[0]


assert run(good()) == ([], []), run(good())
assert any('GZ:无' in e for e in errs(good(stations=['GZ:无']))), errs(good(stations=['GZ:无']))
assert errs(good(lines=['GZ99'])), 'unknown line'
assert errs(good(city='XX', lines=[], stations=[])), 'unknown city'
assert errs(good(to='2027-01-09')), 'to before from'
assert errs(good(**{'from': '2027-13-01'})), 'bad date'
assert errs(good(to='')) == [], errs(good(to=''))
for k in ('en', 'zh'):
    assert errs(good(**{k: ''})), 'blank ' + k
    assert errs(good(**{k: '   '})), 'spaces ' + k
    n = good(); del n[k]
    assert errs(n), 'missing ' + k
assert errs(good(src='http://example.org/a')), 'http src'
n = good(); del n['src']
assert errs(n), 'missing src'
assert errs(good(kind='bad')), 'bad kind'
assert errs(good(), good()), 'duplicate id'
assert errs(doc={'updated': '2026-12-21'}), 'no notices list'
assert errs(doc={'notices': []}), 'no updated'
assert errs(good(stations=['SZ:罗湖'])), 'station in another city'
assert errs(good(lines={'GZ1': 1})), 'lines not a list'
assert errs(good(stations='GZ:公园前')), 'stations not a list'
e, w = run(good(**{'from': '2026-12-01'}, to='2026-12-31'))
assert e == [] and any('expired' in x for x in w), (e, w)
e, w = run(good(**{'from': '2026-10-01'}, to=''))   # open-ended: shown 30 days, then expired
assert e == [] and any('expired' in x for x in w), (e, w)

NOT_YET = 'Line 1 grows. The new stations are not in Lin Express yet.'
e, w = run(good(**{'from': '2027-01-08'}, to='', en=NOT_YET))   # it has started: is the text still true?
assert e == [] and any('still true' in x for x in w), (e, w)
assert run(good(**{'from': '2027-01-09'}, to='', en=NOT_YET)) == ([], []), 'starts tomorrow'
assert run(good(**{'from': '2027-01-08'})) == ([], []), 'started, but says nothing about the app'

LIDS = ({'GZ:体育西路': 'GZ', 'GZ:公园前': 'GZ'}, {'GZ1': 'GZ', 'SZ1': 'SZ'}, {'GZ', 'SZ'})
assert validate({'updated': '2026-12-21', 'notices': [good(lines=['SZ1'], stations=[])]}, *LIDS, TODAY)[0], 'line in another city'
assert validate({'updated': '2026-12-21', 'notices': [good()]}, *LIDS, TODAY) == ([], []), 'same city line ok'
st, ln, ct = load_ids(ROOT)
assert ln.get('GZ1') == 'GZ', 'load_ids gives each line its city'
assert st.get('GZ:体育西路') == 'GZ' and 'GZ1' in ln and 'XA' in ct and 'T:港澳碼頭' in st, 'load_ids'
assert any(k.startswith('XA:') for k in st), 'pack stations loaded'
doc = json.load(open(os.path.join(ROOT, 'notices.json'), encoding='utf-8'))
assert validate(doc, st, ln, ct, date.today())[0] == [], validate(doc, st, ln, ct, date.today())[0]
print('ok')
