"""Turn a JPEG system map master into the published WebP files.

export(src, out_dir, stem) writes out_dir/stem.webp (same pixel size, quality 80)
and out_dir/stem-pre.webp (longest side 1000 px, quality 60), and returns
{'file','pre','w','h','kb','prekb','hash'}. The master is never changed.
Both files are left alone when they are newer than the master.
"""
import hashlib, os
from PIL import Image

FULL_Q, PRE_Q, PRE_SIDE = 80, 60, 1000

def export(src, out_dir, stem):
    os.makedirs(out_dir, exist_ok=True)
    full, pre = os.path.join(out_dir, stem + '.webp'), os.path.join(out_dir, stem + '-pre.webp')
    t = os.path.getmtime(src)
    if not (os.path.exists(full) and os.path.exists(pre) and os.path.getmtime(full) > t and os.path.getmtime(pre) > t):
        with Image.open(src) as im:
            im = im.convert('RGB')
            im.save(full, 'WEBP', quality=FULL_Q, method=6)
            p = im.copy()
            p.thumbnail((PRE_SIDE, PRE_SIDE), Image.LANCZOS)
            p.save(pre, 'WEBP', quality=PRE_Q, method=6)
    with Image.open(full) as im:
        w, h = im.size
    data = open(full, 'rb').read()
    return {'file': stem + '.webp', 'pre': stem + '-pre.webp', 'w': w, 'h': h,
            'kb': round(len(data) / 1024), 'prekb': round(os.path.getsize(pre) / 1024),
            'hash': hashlib.sha256(data).hexdigest()[:8]}
