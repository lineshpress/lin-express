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
| `template.html` | The app: layout, styles and all JavaScript (routing, map, Easy view, guide, install/offline logic). Placeholders `/*DATA*/`, `/*GZIMG*/`, `/*SZIMG*/`, `/*ICON*/` and `<!--PWA-->` are filled in by `build.py`. |
| `data.json` | Stations and lines used by the app (built by `build_data.py`). |
| `gz_map.jpg`, `sz_map.jpg` | The official system maps shown in the Maps tab. |
| `icon.png` | Small icon embedded in the single-file version. |
| `gz/`, `sz/` | Wikipedia line articles (wikitext) the station lists were parsed from. |
| `lines_raw.json` | Parsed station lists per line (built by `build_lines.py`). |
| `coords_cache*.json` | Station coordinates fetched from Wikipedia. |
| `tools/build_lines.py` | Line definitions (names, colours, termini, branches) → `lines_raw.json`. |
| `tools/build_data.py` | Cleans coordinates, estimates missing ones, adds pinyin and nicknames → `data.json`. |
| `tools/parse.py`, `tools/fetchraw.py`, `tools/coords_raw.py`, `tools/coords_sz.py` | Wikipedia download and parsing helpers (only needed to refresh data). |
| `tools/test3.js`, `tools/mob.js`, `tools/feat.js` | Playwright checks against `source/build/lin-express.html`. Pass a folder for screenshots, e.g. `node source/tools/mob.js /tmp`. |

## Updating the network

1. Edit line definitions in `tools/build_lines.py` (new stations, extensions, termini).
2. If new stations need coordinates, run `tools/coords_raw.py` / `tools/coords_sz.py`
   (they fetch from Wikipedia and cache results).
3. `python3 source/tools/build_lines.py && python3 source/tools/build_data.py`
4. `python3 source/tools/build.py`, check the result, commit.

Timing model, rail options between the cities, station tips, fares and the phrasebook are in
`template.html` (search for `RAIL`, `TIPS`, `fareOf`, `PHR`).

## Credits

Station lists, line colours and coordinates come from English Wikipedia articles on the
Guangzhou Metro and Shenzhen Metro, available under CC BY-SA 4.0; the wikitext copies in
`gz/` and `sz/` are under the same licence. The system maps are the official Guangzhou Metro
and Shenzhen Metro maps.
