"""Turn a JPEG system map master into the published WebP files.

export(src, out_dir, stem) writes out_dir/stem.webp (same pixel size, quality 80)
and out_dir/stem-pre.webp (longest side 1000 px, quality 60), and returns
{'file','pre','w','h','kb','prekb','hash'}. The master is never changed.

Re-encoding is skipped when the master's content and the settings are the same as last
time (recorded in out_dir/.sources.json, committed with the maps). File dates are not used:
a fresh clone dates every file at checkout, and re-encoding with another WebP library
version would change every map's bytes, and so every city's version, making all phones
download their saved maps again for nothing.
"""
import hashlib, json, os
from PIL import Image

FULL_Q, PRE_Q, PRE_SIDE = 80, 60, 1000
MANIFEST = '.sources.json'

def export(src, out_dir, stem):
    os.makedirs(out_dir, exist_ok=True)
    full, pre = os.path.join(out_dir, stem + '.webp'), os.path.join(out_dir, stem + '-pre.webp')
    mpath = os.path.join(out_dir, MANIFEST)
    man = json.load(open(mpath)) if os.path.exists(mpath) else {}
    key = '%s q%d p%d s%d' % (hashlib.sha256(open(src, 'rb').read()).hexdigest()[:16], FULL_Q, PRE_Q, PRE_SIDE)
    if not (os.path.exists(full) and os.path.exists(pre) and man.get(stem) == key):
        with Image.open(src) as im:
            im = im.convert('RGB')
            im.save(full, 'WEBP', quality=FULL_Q, method=6)
            p = im.copy()
            p.thumbnail((PRE_SIDE, PRE_SIDE), Image.LANCZOS)
            p.save(pre, 'WEBP', quality=PRE_Q, method=6)
        man[stem] = key
        json.dump(dict(sorted(man.items())), open(mpath, 'w'), indent=1)
    with Image.open(full) as im:
        w, h = im.size
    data = open(full, 'rb').read()
    return {'file': stem + '.webp', 'pre': stem + '-pre.webp', 'w': w, 'h': h,
            'kb': round(len(data) / 1024), 'prekb': round(os.path.getsize(pre) / 1024),
            'hash': hashlib.sha256(data).hexdigest()[:8]}

def prune(out_dir, stems):
    """Remove published map files (.webp, .jpg) that are not one of stems, and their records.
    Returns the names removed. Other files are left alone."""
    keep = {s + '.webp' for s in stems} | {s + '-pre.webp' for s in stems}
    removed = [f for f in os.listdir(out_dir) if f.endswith(('.webp', '.jpg')) and f not in keep]
    for f in removed: os.remove(os.path.join(out_dir, f))
    mpath = os.path.join(out_dir, MANIFEST)
    if os.path.exists(mpath):
        man = json.load(open(mpath))
        if set(man) - set(stems):
            json.dump({k: v for k, v in sorted(man.items()) if k in stems}, open(mpath, 'w'), indent=1)
    return removed
