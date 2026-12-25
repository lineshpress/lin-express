"""The list of updates (news.py). Prints "ok"."""
import copy, json, os, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import news
L = news.load(); assert news.check(L) == [], news.check(L)
L = [r for r in L if r['v'] in ('1.0', '')]                                # the rest is about the rules, not about what is newest today
def bad(change, word):
    x = copy.deepcopy(L); change(x); e = news.check(x); assert any(word in s for s in e), (word, e)
bad(lambda x: x[0].update(v='1'), 'name'); bad(lambda x: x[0].update(v='1.0.0.1'), 'name')
bad(lambda x: x.insert(0, {'v': '1.0', 'date': '2026-12-25', 'items': [['fixed', ['a', '甲']]]}), 'order')
bad(lambda x: x.insert(0, {'v': '1.0.1', 'date': '2026-12-20', 'items': [['fixed', ['a', '甲']]]}), 'date')
bad(lambda x: x.insert(0, {'v': '1.0.1', 'date': '2026-12-25', 'big': True, 'items': [['fixed', ['a', '甲']]]}), 'big')
bad(lambda x: x.insert(0, {'v': '1.1', 'date': '2026-12-25', 'items': [['fixed', ['a', '甲']]]}), 'big')
bad(lambda x: x[0]['title'].__setitem__(1, 'Six themes'), 'Chinese'); bad(lambda x: x[0]['title'].pop(), 'Chinese')
bad(lambda x: x[0]['cards'][0].update(go='nowhere'), 'go'); bad(lambda x: x[0]['cards'][0].update(pic='nothing'), 'picture')
bad(lambda x: x[0]['items'].append(['odd', ['a', '甲']]), 'tag')
assert news.key('1.10') > news.key('1.9.9') > news.key('1.9') > news.key('0')
# the page for people who are new to the app (first.json) is looked at with every big update
F = news.first(); B = next(r['v'] for r in news.load() if r.get('big')); assert news.check_first(F, B) == [], news.check_first(F, B)
def badf(change, word):
    x = copy.deepcopy(F); change(x); e = news.check_first(x, B); assert any(word in s for s in e), (word, e)
badf(lambda x: x.update({'for': '0.9'}), 'first.json'); badf(lambda x: x['cards'][0]['p'].pop(), 'Chinese'); badf(lambda x: x['cards'][0].update(pic='nothing'), 'picture')
badf(lambda x: x['cards'][0].update(go='nowhere'), 'go'); badf(lambda x: x.update(cards=x['cards'] * 2), 'cards')
assert set(c['pic'] for c in F['cards']) <= set(news.bundle()['pics'])
# ship: a changed app needs a new name (against the real list, whatever is on top)
R = news.load()
d = tempfile.mkdtemp(); live, sw, here = (os.path.join(d, n) for n in ('news.json', 'live-sw.js', 'sw.js'))
def named(l, a, b):
    json.dump(l, open(live, 'w')); open(sw, 'w').write("const V='lin-express-%s';" % a); open(here, 'w').write("const V='lin-express-%s';" % b)
    r = subprocess.run([sys.executable, news.__file__, '--named', live, sw, here], capture_output=True, text=True); return r.returncode, r.stdout
assert named([], 'aaaaaaaaaa', 'bbbbbbbbbb')[0] == 0                       # the first named one
assert named(R, 'aaaaaaaaaa', 'aaaaaaaaaa')[0] == 0                        # nothing changed
assert named(R, 'aaaaaaaaaa', 'bbbbbbbbbb')[0] == 1                        # changed, same name
assert named([dict(L[0], v='99.0')] + R, 'aaaaaaaaaa', 'bbbbbbbbbb')[0] == 1  # older than the live one
print('ok')
