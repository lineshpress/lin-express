# Lin Express source

Everything needed to rebuild the Lin Express app. The files in the repository root
(`index.html`, `sw.js`, `manifest.webmanifest`, icons) are generated from this folder;
GitHub Pages serves them.

## Rebuild the app

```
pip install pillow pypinyin
python3 source/tools/build.py
```

This rewrites the site files in the repository root and also writes a single offline file,
`source/build/lin-express.html` (not committed). Commit the root files to publish; installed
phones pick up the new version the next time they open the app online, because the service
worker's version is a hash of the app files.

## What is here

| Path | What it is |
|---|---|
| `template.html` | The app: layout, styles and all JavaScript (routing, map, Easy view, guide, install/offline logic). Placeholders `/*DATA*/`, `/*MAP_GZ*/` … `/*MAP_MO*/`, `/*ICON*/` and `<!--PWA-->` are filled in by `build.py`. |
| `data_region.json` | Everything the app routes over: stations, metro/tram/rail lines, walking and border links, city names (built by `build_region.py`). |
| `data.json`, `lines_raw.json` | Guangzhou and Shenzhen metro data, the starting point for `build_region.py` (built by `build_lines.py` and `build_data.py`). |
| `maps/*.jpg` | System maps for the Maps tab (sources and licences below). The installable app loads them as separate files; the single-file build inlines them. |
| `icon.png` | Small icon embedded in the single-file version. |
| `gz/`, `sz/`, `fs/`, `dg/`, `hk/`, `mo/`, `tram/`, `rail/`, `mod/` | Wikipedia articles (wikitext) the station lists were parsed from. |
| `coords_cache*.json`, `coords_links.json` | Station coordinates fetched from Wikipedia. |
| `coords_dg_map.json` | Dongguan Line 1 positions read off the georeferenced Dongguan map (their articles have no coordinates yet). |
| `tools/build_lines.py` | Guangzhou/Shenzhen line definitions → `lines_raw.json`. |
| `tools/build_data.py` | Cleans coordinates, estimates missing ones, adds pinyin and nicknames → `data.json`. |
| `tools/region_lines.py` | Foshan, Dongguan, trams, Hong Kong, Macau, rail services (stations, frequency, speed, fare rate) and border/walking links. |
| `tools/build_region.py` | Merges everything into `data_region.json`: shared stations, coordinates, rail–metro links, search aliases. |
| `tools/parse.py`, `tools/parse2.py`, `tools/parse_hk.py`, `tools/fetchraw.py`, `tools/coords_*.py` | Wikipedia download and parsing helpers (only needed to refresh data). |
| `tools/test3.js`, `tools/mob.js`, `tools/feat.js` | Playwright checks against `source/build/lin-express.html`. Pass a folder for screenshots, e.g. `node source/tools/mob.js /tmp`. |

## Updating the network

1. Guangzhou/Shenzhen metro: edit `tools/build_lines.py`, then
   `python3 source/tools/build_lines.py && python3 source/tools/build_data.py`.
2. Everything else (other cities, trains, borders): edit `tools/region_lines.py`. New stations
   get coordinates from `tools/coords_region.py` (fetches from Wikipedia and caches).
3. `python3 source/tools/build_region.py && python3 source/tools/build.py`, check the result, commit.

The timing model, station tips, fares and the phrasebook are in `template.html` (search for
`hopT`, `TIPS`, `fareText`, `PHR`). Popular trips on the Trains tab are `POP`.

## Credits

Station lists, line colours and coordinates come from English Wikipedia articles, available
under CC BY-SA 4.0; the wikitext copies in this folder are under the same licence.

System maps (`maps/`):

| File | Map | Author | Licence |
|---|---|---|---|
| `gz.jpg` | Guangzhou Metro Network (Feb 2026) | Alan Fan Pei, Wikimedia Commons | CC BY-SA 4.0 |
| `fs.jpg` | Guangzhou–Foshan Metro Diagram (Jul 2026) | Tim Wu (TimWu007), Wikimedia Commons | CC BY-SA 4.0 |
| `sz.jpg` | Shenzhen Metro official system map | Shenzhen Metro (supplied by the app owner) | — |
| `dg.jpg` | Dongguan Rail Transit System Map (Dec 2025) | Kmchang28, Wikimedia Commons | CC BY-SA 4.0 |
| `hk.jpg` | Hong Kong Railway Route Map (2022) | Sameboat, Wikimedia Commons | Public domain |
| `mo.jpg` | Macau LRT route map (Jul 2025) | Fei0316, Wikimedia Commons | CC BY-SA 4.0 |
