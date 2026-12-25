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
| `template.html` | The app: layout, styles and all JavaScript (routing, map, Easy view, guide, install/offline logic). Placeholders `/*DATA*/`, `/*MAP_GZ*/` … `/*MAP_MO*/`, `/*ICON*/`, `/*FONTS*/`, `/*LOOKS*/`, `/*INTRO*/` and `<!--PWA-->` are filled in by `build.py`. |
| `looks.css` | The whole stylesheet: the station sign look, light and dark. Every colour is a variable set in the first two blocks (`:root` and `@dark`); nothing below them uses a raw colour, and `tools/sign.js` checks that. Corners, text size, map position and the connecting line follow `html[data-corners]`, `[data-text]`, `[data-map]` and `[data-line]`. |
| `intro.css`, `seal.png` | Start-up animations (Mixed, Seal stamp, Route line, Quiet fade, Seal first) and the first-run setup page. The seal is inlined at `/*SEAL*/`. Settings are saved in localStorage as `lin-setup`, `lin-intro`, `lin-theme`, `lin-easy`, `lin-text`, `lin-corners`, `lin-map` and `lin-line`; the gear at the top changes the look. |
| `fonts/Figtree.woff2` | Figtree (latin subset, SIL Open Font Licence), inlined so it works offline. Chinese text uses the phone's own fonts. |
| `exits_cache.json` | Station exits (exit letter → streets and landmarks) from Wikipedia station articles, made by `tools/exits_fetch.py`. |
| `data_base.json` | What is built into the app: Guangdong, Hong Kong and Macau, plus `packs`, the index of downloadable cities (sizes, versions, searchable names). Made by `tools/build_packs.py`. |
| `data_region.json` | Everything the app routes over: stations, metro/tram/rail/ferry/bus lines, walking and border links, city names, places for search and station exits (built by `build_region.py`). |
| `data.json`, `lines_raw.json` | Guangzhou and Shenzhen metro data, the starting point for `build_region.py` (built by `build_lines.py` and `build_data.py`). |
| `maps/*.jpg` | System maps for the Maps tab (sources and licences below). The installable app loads them as separate files; the single-file build inlines them. |
| `icon.png` | Small icon embedded in the single-file version. |
| `gz/`, `sz/`, `fs/`, `dg/`, `hk/`, `mo/`, `wh/`, `tram/`, `rail/`, `mod/` | Wikipedia articles (wikitext) the station lists were parsed from. |
| `coords_cache*.json`, `coords_links.json` | Station coordinates fetched from Wikipedia. |
| `coords_osm.json` | Positions from OpenStreetMap (via the Overture Maps transit extract) for stations Wikipedia has no or wrong coordinates for; preferred for Wuhan. Made by `tools/coords_osm.py`; © OpenStreetMap contributors, ODbL. |
| `coords_dg_map.json` | Dongguan Line 1 positions read off the georeferenced Dongguan map (their articles have no coordinates yet). |
| `tools/build_lines.py` | Guangzhou/Shenzhen line definitions → `lines_raw.json`. |
| `tools/build_data.py` | Cleans coordinates, estimates missing ones, adds pinyin and nicknames → `data.json`. |
| `tools/region_lines.py` | Foshan, Dongguan, trams, Hong Kong, Macau, Wuhan, rail services (stations, frequency, speed, fare rate), ferries and the bridge shuttle bus (`TERM`, `BOATBUS`), Macau buses (`MOCITY`) and border/walking links. |
| `tools/places.py` | Landmarks, airports, malls and border ports people search for, each tied to its nearest station. |
| `tools/exits_fetch.py` | Downloads station exits from Wikipedia into `exits_cache.json` (Hong Kong stations and Guangzhou/Foshan/Shenzhen interchanges). |
| `tools/pack_meta.py` | Which cities are downloadable region packs, grouped by province, with each city's fares, hours, speeds, payment text, station tips, popular trips and map; and which train services form the "trains between regions" pack. |
| `tools/build_packs.py` | Splits `data_region.json` into `data_base.json` and `packs/<CITY>.json` + `packs/CNR.json` in the repository root. Run automatically by `build.py`. |
| `tools/build_region.py` | Merges everything into `data_region.json`: shared stations, coordinates, rail–metro links, search aliases. |
| `tools/parse.py`, `tools/parse2.py`, `tools/parse_hk.py`, `tools/fetchraw.py`, `tools/coords_*.py` | Wikipedia download and parsing helpers (only needed to refresh data). |
| `tools/test3.js`, `tools/mob.js`, `tools/feat.js` | Playwright checks against `source/build/lin-express.html`. Pass a folder for screenshots, e.g. `node source/tools/mob.js /tmp`. |
| `tools/packs.js` | Region-pack checks (search → download → plan, remove, first-run setup, offline). Serve the repository root first: `python3 -m http.server 8765`. |
| `line_status.json` | Proof that every line and station is running: when each line was last confirmed, what its Wikipedia page says that needs an answer, the answers, what is shut, and what to look at again on which date. |
| `tools/line_status.py` | The check on it (part of every release), and the download of the pages (`--fetch`). Tests: `test_line_status.py`. |
| `tools/taxi.js` | Checks of the DiDi tip (when it comes up, its popup, the dashed line on the map) and of the card for going by car. |
| `tools/guide.js` | Checks of the guide (`g1`, `g4`), the city list (`g2`) and the smooth route map (`g3`). |
| `tools/themes.py` | The six themes: their colours, light and dark, and the drawings under the top bar. `build.py` puts them in the page. |
| `tools/themes.js` | Checks of the themes: choosing (`t1`), contrast and line colours (`t2`), every screen (`t3`), the set-up (`t4`), the picture in the top bar (`t5`), reading over the picture (`t6`). `webkit.js`: the main paths in WebKit, Safari's engine. `samelook.js`: what looks different from the live version. |
| `news.json`, `tools/news.py` | The releases: names, dates and what changed, English and Chinese (format in `news.py`; `test_news.py`). `tools/news.js`: who sees what after an update (`n1`, `n2`), the pages (`n3`), feedback (`n4`), sizes, words and colours (`n5`). `updbtn.js`: the update itself, with made-up releases. |
| `tools/sign.js` | Checks of the look and every screen: settings, bar, form, answer, boards, map, guide, other tabs. `node source/tools/sign.js /tmp/shots t5` runs one part. |

## Region packs

The app keeps Guangdong, Hong Kong and Macau built in; every other city is a download. The
app stores downloaded packs in IndexedDB (`lin-packs`) and merges them into the network before
it builds anything, so they work offline. To add a city: add its lines to `tools/region_lines.py`
(as for Wuhan), its province and settings to `tools/pack_meta.py`, then run `build.py`. The
app offers the download when someone searches for one of its stations or places, in the
first-run setup and in Help → Downloads. Changing a pack changes its version, and installed
apps fetch the new copy in the background.

## Adding a city (step by step)

1. `python3 source/tools/city_catalog.py --lookup` (once): finds each system's Wikidata item and
   stores it in `cities/catalog.json`. `city_catalog.py` lists every mainland city with a metro.
2. `python3 source/tools/add_city.py CODE`: downloads the lines and stations from Wikidata into
   `cities/CODE.json` (stations in order, loops and branches found, depots and unopened stations
   left out), fills missing positions from OpenStreetMap, and prints a report of anything doubtful:
   long hops, stations left out, and `CHECK` lines wherever it had to guess (a station with no links
   on the line, often a future interchange; a separate stretch joined on by position, which may not
   be open). Queries go to QLever (a fast copy of Wikidata) and fall back to Wikidata's own service;
   both limit how much one address may ask, so a city can take a few minutes. `--cached` re-runs
   from the saved answers in `source/.cache/`.
   Then it compares every line with OpenStreetMap's routes (`tools/osm_check.py`): stations only one
   side has, neighbours that aren't neighbours on OSM, and OSM lines we don't have. Run
   `python3 source/tools/osm_routes.py` once first (about 10 minutes): it reads the metro routes from the
   weekly OpenStreetMap planet file on AWS's public data registry without downloading the whole file.
   Where the two disagree, OSM is often the one that's out of date (lines opened in the last year), so
   check the dates in the Wikidata answers; a station OSM's complete route skips is a warning sign.
   **OpenStreetMap instead:** `python3 source/tools/osm_city.py CODE` builds `cities/CODE.json` from
   OSM's routes alone (Hangzhou, Nanjing, Suzhou, Xi'an, Changsha, Zhengzhou and Qingdao were made
   this way while Wikidata's services were refusing this machine). Each line's services (both
   directions, branch services) are merged and ordered the same way; express services are left out;
   English names are OSM's `name:en` where it has one, otherwise pinyin. OSM maps open stations, but
   it can lag behind a new opening, so compare with the official map, and run `city_wikidata.py`
   later as a second opinion. `tools/wd_prefetch.py` asks Wikidata for many cities in one go.
   City-wide English name corrections go in `fix['en']`.
3. Check every `CHECK` line, long hop and OSM difference against the official map. Corrections go in
   `pack_meta.CITIES[CODE]['fix']` so they survive the next refresh:
   `drop`, `add`, `rename`, `skip` (a whole line), `seq` (a line's whole station order) and `'+'`
   (extra lines, e.g. a branch or a separately run section). A line Wikidata has no stations for can
   be filled with `seq`, taking positions from the OpenStreetMap extract (Tianjin Line 10).
4. Add the city's settings to `pack_meta.CITIES` and its landmarks to `tools/places.py`.
5. `python3 source/tools/build_region.py && python3 source/tools/build.py`, then with the site
   served locally (`python3 -m http.server 8765` from the repository root):
   `node source/tools/citytrips.js CODE "from>to" …` plans trips with the real app and prints time,
   changes, fare and lines; `node source/tools/packs.js` checks downloading.

| File | What it is |
|---|---|
| `cities/<CODE>.json` | A city's lines from Wikidata (CC0) or OpenStreetMap (ODbL, `source: osm`), with the report. |
| `tools/station_pos.py` | Where every station really is, from OpenStreetMap's stops by line -> `coords_true.json`; `--check` stops a release with a station out of place |
| `tools/city_wikidata.py`, `tools/osm_extract.py`, `tools/osm_routes.py`, `tools/osm_check.py`, `tools/osm_city.py`, `tools/osm_line.py`, `tools/wd_prefetch.py`, `tools/add_city.py`, `tools/city_catalog.py`, `tools/citytrips.js` | The steps above. Python needs `pip install pyarrow pypinyin opencc-python-reimplemented`. |

## Updating the network

1. Guangzhou/Shenzhen metro: edit `tools/build_lines.py`, then
   `python3 source/tools/build_lines.py && python3 source/tools/build_data.py`.
2. Everything else (other cities, trains, borders): edit `tools/region_lines.py`. New stations
   get coordinates from `tools/coords_region.py` (fetches from Wikipedia and caches).
3. `python3 source/tools/build_region.py && python3 source/tools/build.py`, check the result, commit.

The timing model, station tips, fares and the phrasebook are in `template.html` (search for
`hopT`, `TIPS`, `fareText`, `PHR`). Popular trips on the Trains tab are `POP`. Typical first and
last departures per system are `SVC`, border opening hours `BSVC`: these are approximate and
drive the "Check the time" warnings for Leave at / Arrive by.

## Credits

Station lists, line colours and coordinates come from English Wikipedia articles, available
under CC BY-SA 4.0; the wikitext copies in this folder are under the same licence. Some station
positions (`coords_osm.json`) come from OpenStreetMap, © OpenStreetMap contributors, ODbL 1.0.

System maps (`maps/`):

| File | Map | Author | Licence |
|---|---|---|---|
| `gz.jpg` | Guangzhou Metro Network (Feb 2026) | Alan Fan Pei, Wikimedia Commons | CC BY-SA 4.0 |
| `fs.jpg` | Guangzhou–Foshan Metro Diagram (Jul 2026) | Tim Wu (TimWu007), Wikimedia Commons | CC BY-SA 4.0 |
| `sz.jpg` | Shenzhen Metro official system map | Shenzhen Metro (supplied by the app owner) | — |
| `dg.jpg` | Dongguan Rail Transit System Map (Dec 2025) | Kmchang28, Wikimedia Commons | CC BY-SA 4.0 |
| `hk.jpg` | Hong Kong Railway Route Map (2022) | Sameboat, Wikimedia Commons | Public domain |
| `mo.jpg` | Macau LRT route map (Jul 2025) | Fei0316, Wikimedia Commons | CC BY-SA 4.0 |
