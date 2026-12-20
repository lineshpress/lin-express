# Station Exits and Places Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Downloadable cities get "Which exit?" lists from OpenStreetMap entrances and 20–80 searchable places each from Wikidata, with "use exit C (about 500 m)" at the end of routes; Help leads with Amap for anything still missing.

**Architecture:** Two data scripts write committed JSON (`source/exits_osm.json`, `source/places_auto.json`) from cached downloads. `build_region.py` merges them into the data the pack build already splits per city, so the app gets them through the existing `exits` and `places` fields. The template shows the walking distance and the reworded Help.

**Tech Stack:** Python 3 (urllib, pyarrow, pypinyin; shapely if needed for street geometry), QLever OSM endpoint (entrances, proven), Overture transportation segments on S3 (street names, same bucket pattern as `osm_extract.py`), Wikidata Query Service (places, proven), plain JS in `source/template.html`, Playwright tests.

**Spec:** `docs/superpowers/specs/2026-12-20-exits-places-design.md`

## Global Constraints

- Only pack cities (`pack_meta.CITIES`) get generated exits and places; built-in GZ/SZ/FS/DG/HK/MO exits (`exits_cache.json`) and places (`places.py`) are unchanged.
- Exit line text: `<side> · <street zh> <street pinyin>`, e.g. `south-east · 南大街 Nan Dajie`; the street part is left out when no named street is near. Never invented text.
- A place is attached only to a station of its own city within 1,500 m (straight line); otherwise dropped.
- Places per city: `clamp(round(stations / 5), 20, 80)`, highest Wikidata sitelink count first.
- No non-places (events, dynasties, districts, people) in places.
- Data © OpenStreetMap contributors (ODbL), Wikidata (CC0): credit in Help › About.
- Commit with the project's attribution lines; never a model id in commits or code.

## Review Focus

- Entrance refs in odd formats (`A1`, `1号口`, `Exit B`, `B出入口`, `C口`, `西南口`) are normalised or skipped, never shown raw (Task 1 test).
- Interchange stations: entrances of all halls end up once each under the one station id, letters sorted naturally (A, B, C2, D10) (Task 1 test).
- A place near a city edge must not attach to a station of a different city (Task 2 test).
- Places whose English label is missing, a Q-id, or identical to the Chinese are skipped; Chinese label prefers simplified (`zh-hans`/`zh-cn`) (Task 2 test).
- Built-in data unchanged: `GZ:杨箕` exits and the Canton Tower place are exactly as before (Task 3 test).

---

### Task 1: Exits from OpenStreetMap entrances

**Files:**
- Create: `source/tools/osm_exits.py`, `source/tools/test_exits_places.py`
- Create (generated, committed): `source/exits_osm.json`

**Interfaces:**
- Produces (pure, tested): `exit_letter(ref: str, name: str) -> str | None`; `side(st_ll: (lat, lon), e_ll: (lat, lon)) -> str` (one of `north`, `north-east`, … or `''` under 25 m); `street_pinyin(zh: str) -> str`; `assign(entrances: list[dict], stations: list[dict]) -> dict[station_id, list[dict]]`.
- Produces (file): `source/exits_osm.json` = `{station_id: [[letter, side, street_zh, street_py, lat, lon], …]}` for pack-city stations with ≥ 2 lettered exits.
- CLI: `python3 source/tools/osm_exits.py` (fetch + write), `--cached` (write from `source/.cache/osm_entrances.tsv` and `source/.cache/osm_streets.json`).

- [ ] **Step 1: Write failing tests** in `test_exits_places.py` (plain asserts, prints `ok`):
  - `exit_letter`: `('A','')→'A'`, `('a1','')→'A1'`, `('Exit B','')→'B'`, `('1号口','')→'1'`, `('B出入口','')→'B'`, `('','咸宁路-C口')→'C'`, `('','万胜围站 A出入口')→'A'`, `('','安贞门站西南口')→None`, `('','柳洲东路#1')→'1'`, `('Gate No. 3','')→'3'`.
  - `side((34.26,108.94),(34.262,108.942))=='north-east'`; `side(x, x)==''`.
  - `street_pinyin`: `南大街→'Nan Dajie'`, `南京东路→'Nanjing Donglu'`, `东直门外大街→'Dongzhimenwai Dajie'`, `解放路→'Jiefang Lu'`, `人民广场→'Renmin Guangchang'`.
  - `assign`: two halls of one interchange (entrances 200 m apart, both within 350 m of station S) → S gets both, duplicate letter kept once (nearest to the station), order `['A','B','C2','D10']` for refs D10, C2, A, B; an entrance 500 m from every station is dropped; an entrance whose name contains station T's Chinese name goes to T even when S is nearer (both within 600 m).
- [ ] **Step 2:** `python3 source/tools/test_exits_places.py` → fails (module missing).
- [ ] **Step 3:** Implement helpers. `street_pinyin`: split a known suffix (东路 西路 南路 北路 中路 大街 大道 路 街 巷 道 广场 胡同 桥 里), pinyin the stem joined and the suffix joined, each capitalised, space between. `assign`: candidate stations within 600 m; name match on the station Chinese name without 站 wins, else nearest within 350 m.
- [ ] **Step 4:** Tests → `ok`.
- [ ] **Step 5:** Fetch + write. Entrances: QLever `osm-planet` TSV export of `railway=subway_entrance` with `ref`, `name`, WKT (the query proven in this session; keep China-bbox rows). Streets: Overture `theme=transportation/type=segment`, subtype road, named, read only row groups overlapping the pack-city boxes (`update_check.boxes()`), nearest named segment within 80 m of each entrance. Stations: `source/data_region.json`, pack cities, non-rail, real positions (no `est`). Print per-city coverage `CODE: stations with exits / stations`.
- [ ] **Step 6:** `python3 source/tools/osm_exits.py` → writes `source/exits_osm.json`; total stations with exits ≥ 2,500; Xi'an ≥ 200.
- [ ] **Step 7: Commit** (`osm_exits.py`, test, `exits_osm.json`).

### Task 2: Places from Wikidata

**Files:**
- Create: `source/tools/wd_places.py`; Modify: `source/tools/test_exits_places.py`
- Create (generated, committed): `source/places_auto.json`

**Interfaces:**
- Consumes: `source/exits_osm.json` (Task 1) for the best exit.
- Produces (pure, tested): `pick_places(items: list[dict], stations: list[dict], exits: dict, curated: list[tuple], n: int) -> list[list]`; item = `{qid, en, zh, lat, lon, links, kind}`.
- Produces (file): `source/places_auto.json` = `[[en, zh, station_id, words, exit_or_None, None, metres], …]` (same shape as `places.py` entries plus metres at index 6).
- CLI: `python3 source/tools/wd_places.py` (fetch + write), `--cached` (from `source/.cache/wd_places_CODE.json`).

- [ ] **Step 1: Failing tests** for `pick_places`:
  - place 600 m from station X (city XA) and 400 m from station Y (city HZ-other) when processing XA's stations only → attached to X with metres 600 (rounded to 50).
  - place 1,600 m from every station → dropped.
  - items with en `Q123`, en == zh, or no en → dropped; zh taken as given (caller passes simplified first).
  - curated duplicate (same zh or same en, case-insensitive) → dropped.
  - two items with the same zh → only the higher `links` kept.
  - exit: X has exits A (near the place) and B (far) → exit `'A'`; station without exits → `None`.
  - `n=2` with 3 valid items → the 2 with most `links`.
  - words: `kind` museum → words contain `museum`.
- [ ] **Step 2:** Run → fails.
- [ ] **Step 3:** Implement. Query per pack city box (WDQS `wikibase:box`, 1 s pause between cities, retry on 429 honouring Retry-After): `?i wdt:P31/wdt:P279* ?root` with roots tourist attraction Q570116, museum Q33506, park Q22698, religious building Q24398318, university Q3918, hospital Q16917, stadium Q483110, shopping mall Q31374404, square Q174782, archaeological site Q839954, zoo Q43501, botanical garden Q167346, amusement park Q194195, theatre Q24354, tower Q12518, palace Q16560, city gate Q82117; MINUS railway/metro stations (Q55488, Q928830); labels en and zh-hans → zh-cn → zh; sitelinks ≥ 3; kind = the root's short word.
- [ ] **Step 4:** Tests → `ok`.
- [ ] **Step 5:** `python3 source/tools/wd_places.py` → `source/places_auto.json`; print per-city counts; spot-check Xi'an includes Giant Wild Goose Pagoda 大雁塔 with an exit, and no "Han dynasty".
- [ ] **Step 6: Commit.**

### Task 3: Into the app

**Files:**
- Modify: `source/tools/build_region.py`, `source/tools/build_packs.py`, `source/template.html`
- Create: `source/tools/exits.js` (Playwright)

**Interfaces:**
- Consumes: `exits_osm.json`, `places_auto.json`.
- Produces: pack `exits[id] = [[letter, text]]` with text `side · street_zh street_py` (side alone when no street); pack places with metres at index 6; app `PLACES` items gain `m`.

- [ ] **Step 1: Failing test** `exits.js` (SW blocked): fresh phone, type `Giant Wild Goose` → suggestion offers the Xi'an download; after downloading XA, plan from `钟楼` to `Giant Wild Goose Pagoda` → result text matches `/use exit [A-Z]\d*/` and `/about \d+(\.\d)? ?(m|km)/`; the station's "Which exit?" list has ≥ 2 items whose text matches `/(north|south|east|west)/`; built-in check: `LX.EXITS['GZ:杨箕']` equals the current 5 entries and the Canton Tower place is unchanged; Help › Finding a station: first link inside `#h-find` points to `uri.amap.com`; Help › What's missing mentions `Station exits`.
- [ ] **Step 2:** `node source/tools/exits.js` → fails.
- [ ] **Step 3:** `build_region.py`: exits = curated cache, plus `exits_osm.json` for ids not in the cache, text formatted as above; places = `places.py` + `places_auto.json` (ids must exist in ST; drop others with a printed count). `build_packs.py`: add a `'*'` gap `{'t': 'Station exits: not available yet for <city list>.', 'k': ['exit', '出口']}` for pack cities where < 10% of stations have exits. Template: `PLACES` map reads `m`; place text becomes `use exit C (about 500 m)` / `about 1.2 km from the station; ask at the exit map (出口)` (metres ≥ 1000 shown in km, 1 decimal); Help `#h-find` opens with "Not in Lin Express? Search it in Amap" and a direct Amap button (`https://uri.amap.com/search?keyword=&callnative=1`), Baidu and AI tips below; About credits OSM/Wikidata for exits and places.
- [ ] **Step 4:** `python3 source/tools/build.py`, then `node source/tools/exits.js` → `ERR []`.
- [ ] **Step 5:** Regression: `node source/tools/searchcheck.js` (places add names: still 0 missed), `python3 source/tools/audit.py` (no new findings).
- [ ] **Step 6: Commit.**

### Task 4: Monthly refresh and ship

**Files:**
- Modify: `source/tools/update_check.py`

- [ ] **Step 1:** `fetch()` also runs `osm_exits.py` and `wd_places.py` in a mode that refreshes caches only (`--fetch-only`); the report gains "Exits and places" with the number of stations whose exits would change and places added/removed if the scripts were re-run with `--cached` (compare computed vs committed).
- [ ] **Step 2:** `python3 source/tools/update_check.py --cached` → report shows the section with 0 changes.
- [ ] **Step 3:** Full suite: `node source/tools/{test3,mob,feat,packs,dlui,updbtn,maps,swfirst,exits}.js` → all `ERR []`; `python3 source/tools/test_webp_maps.py`, `test_exits_places.py` → `ok`.
- [ ] **Step 4:** Final review, fix pass, push to `main-/-(root)`, check the Pages deployment, update the artifact.
