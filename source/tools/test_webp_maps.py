"""Test for webp_maps.export: python3 source/tools/test_webp_maps.py  (prints ok)"""
import os, sys, tempfile, time
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from webp_maps import export

src = os.path.join(HERE, '..', 'maps', 'gz.jpg')
d = tempfile.mkdtemp()
r = export(src, d, 'gz')
full, pre = os.path.join(d, r['file']), os.path.join(d, r['pre'])
assert r['file'] == 'gz.webp' and r['pre'] == 'gz-pre.webp', r
assert os.path.exists(full) and os.path.exists(pre)
master = Image.open(src).size
with Image.open(full) as im:
    assert im.format == 'WEBP' and im.size == master, (im.size, master)
assert (r['w'], r['h']) == master
with Image.open(pre) as im:
    assert im.format == 'WEBP' and max(im.size) == 1000, im.size
assert r['kb'] < 0.7 * os.path.getsize(src) / 1024, (r['kb'], os.path.getsize(src) // 1024)
assert r['prekb'] == round(os.path.getsize(pre) / 1024) and r['kb'] == round(os.path.getsize(full) / 1024)
assert len(r['hash']) == 8 and int(r['hash'], 16) >= 0
m1, m2 = os.path.getmtime(full), os.path.getmtime(pre)
time.sleep(0.05)
r2 = export(src, d, 'gz')
assert (os.path.getmtime(full), os.path.getmtime(pre)) == (m1, m2), 'rewrote outputs'
assert r2 == r, (r2, r)
# a fresh clone gives the master a newer date than the outputs: content decides, not dates
import shutil, webp_maps
d2 = tempfile.mkdtemp(); s2 = os.path.join(d2, 'src.jpg'); shutil.copy(src, s2)
o2 = os.path.join(d2, 'out'); export(s2, o2, 'gz'); f2 = os.path.join(o2, 'gz.webp'); m3 = os.path.getmtime(f2)
time.sleep(0.05); later = time.time() + 100; os.utime(s2, (later, later))
export(s2, o2, 'gz')
assert os.path.getmtime(f2) == m3, 're-encoded an unchanged master because of its date'
# changed settings do re-encode
webp_maps.FULL_Q = 79
try:
    time.sleep(0.05); export(s2, o2, 'gz')
    assert os.path.getmtime(f2) != m3, 'settings changed but the map was not re-encoded'
finally:
    webp_maps.FULL_Q = 80
# maps that are no longer built are removed, with their record; others and unrelated files stay
from webp_maps import prune
d3 = tempfile.mkdtemp(); s3 = os.path.join(d3, 'src.jpg'); shutil.copy(src, s3); o3 = os.path.join(d3, 'out')
export(s3, o3, 'keep'); export(s3, o3, 'gone')
open(os.path.join(o3, 'old.jpg'), 'w').write('x'); open(os.path.join(o3, 'notes.txt'), 'w').write('x')
removed = prune(o3, ['keep'])
left = sorted(os.listdir(o3))
assert left == ['.sources.json', 'keep-pre.webp', 'keep.webp', 'notes.txt'], left
assert sorted(removed) == ['gone-pre.webp', 'gone.webp', 'old.jpg'], removed
import json as _j
assert list(_j.load(open(os.path.join(o3, '.sources.json')))) == ['keep']
print('ok')
