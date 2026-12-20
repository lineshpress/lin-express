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
print('ok')
