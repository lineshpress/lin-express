"""System maps from the Rail Map Painter gallery (github.com/railmapgen/rmp-gallery, GPL-3.0): community maps
drawn in each city's official style, kept up to date by volunteers.

  git clone --depth 1 --filter=blob:none --no-checkout https://github.com/railmapgen/rmp-gallery.git DIR
  python3 source/tools/rmp_maps.py DIR
  -> source/maps/<code>.jpg and source/maps/rmp.json (which pack_meta.py reads to add the map to each city pack)

Only fetches the files it needs (public/resources/thumbnails/<name>.png and metadata/<name>.json).
Official maps from a metro operator are never replaced: Shenzhen keeps its own. Guangzhou and Macau keep
their Wikimedia maps, which were clearer or newer when compared (December 2026).
"""
import datetime, json, os, subprocess, sys
from PIL import Image

Image.MAX_IMAGE_PIXELS = None
SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
# city code -> (gallery name, extra note)
MAPS = {
    'BJ': ('beijing', ''), 'SH': ('shanghai', 'The Songjiang trams are not on this map.'), 'TJ': ('tianjin', ''),
    'CQ': ('chongqing', ''), 'CD': ('chengdu', ''), 'WH': ('wuhan', ''), 'HGH': ('hangzhou', 'Includes the Shaoxing metro.'),
    'SX': ('hangzhou', 'Shaoxing’s lines are on the Hangzhou map: Shaoxing Line 1 meets Hangzhou Line 5 at Guniangqiao.'),
    'NJ': ('nanjing', ''), 'SUZ': ('suzhou', ''), 'XA': ('xian', ''), 'CS': ('changsha', ''), 'ZZ': ('zhengzhou', ''),
    'QD': ('qingdao', ''), 'WX': ('wuxi', ''), 'NB': ('ningbo', ''), 'HF': ('hefei', ''), 'JN': ('jinan', ''),
    'SY': ('shenyang', 'The Hunnan trams are not on this map.'), 'FZ': ('fuzhou', ''), 'XM': ('xiamen', ''),
    'KM': ('kunming', ''), 'DL': ('dalian', ''), 'NN': ('nanning', ''), 'WZ': ('wenzhou', ''),
    'JH': ('jinhuayiwuanddongyang', ''), 'TZ': ('taizhou', ''), 'CHZ': ('changzhou', ''), 'XZ': ('xuzhou', ''),
    'NT': ('nantong', ''), 'LY': ('luoyang', ''), 'HRB': ('harbin', ''), 'CC': ('changchun', ''), 'GY': ('guiyang', ''),
    'WHU': ('wuhu', ''), 'NC': ('nanchang', ''), 'SJZ': ('shijiazhuang', ''), 'TY': ('taiyuan', ''), 'LZ': ('lanzhou', ''),
    'URC': ('urumqi', ''), 'HET': ('hohhot', ''),
    # built into the app (Guangdong pack): these replace the earlier Wikimedia maps, which were older or harder to read
    'HK': ('hongkong', 'West Kowloon (high-speed rail) is next to Austin station.'), 'DG': ('dongguan', ''), 'FS': ('foshan', ''),
}
MAXSIDE, MAXPX = 5200, 13_000_000      # iPhone Safari decodes images up to about 16 MP


def main(repo):
    names = sorted({g for g, _ in MAPS.values()})
    paths = [f'public/resources/{d}/{n}.{e}' for n in names for d, e in (('thumbnails', 'png'), ('metadata', 'json'))]
    subprocess.run(['git', '-c', 'gc.auto=0', '-c', 'maintenance.auto=0', 'checkout', '-q', 'HEAD', '--'] + paths, cwd=repo, check=True)
    out, done = {}, {}
    for code, (g, extra) in MAPS.items():
        meta = json.load(open(os.path.join(repo, 'public/resources/metadata', g + '.json')))
        t = max((h.get('time', 0) for h in meta.get('updateHistory') or []), default=0)
        when = datetime.date.fromtimestamp(t / 1000).strftime('%B %Y') if t else ''
        file = g + '.jpg' if code not in ('HK', 'DG', 'FS') else code.lower() + '.jpg'
        if file not in done:
            im = Image.open(os.path.join(repo, 'public/resources/thumbnails', g + '.png'))
            bg = Image.new('RGB', im.size, 'white')
            bg.paste(im, mask=im.convert('RGBA').split()[3])
            k = min(1, MAXSIDE / max(bg.size), (MAXPX / (bg.width * bg.height)) ** .5)
            if k < 1: bg = bg.resize((round(bg.width * k), round(bg.height * k)), Image.LANCZOS)
            bg.save(os.path.join(SRC, 'maps', file), 'JPEG', quality=82, optimize=True, progressive=False)
            done[file] = bg.size
        city = meta['name']['en']
        note = (f'{city} metro map in the official style, drawn by the Rail Map Painter community '
                f'(railmapgen/rmp-gallery, GPL-3.0){" — updated " + when if when else ""}.' + (' ' + extra if extra else ''))
        out[code] = dict(file=file, note=note, src=g, updated=when, t=t)
        print(f'{code:4s} {file:30s} {done[file]} {os.path.getsize(os.path.join(SRC, "maps", file)) // 1024} KB  {when}')
    json.dump(out, open(os.path.join(SRC, 'maps', 'rmp.json'), 'w'), ensure_ascii=False, indent=1)


if __name__ == '__main__':
    main(sys.argv[1])
