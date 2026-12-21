# Last stretch hand-off and service notices — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** At every trip ending, hand the last stretch to Amap / Apple Maps / DiDi with one tap, and show curated, sourced service notices on the routes they affect.

**Architecture:** Everything app-side lives in `source/template.html` (the single page `build.py` turns into `index.html` and the single-file artifact). A new `notices.json` at the repo root is fetched network-only after the page is up, kept in localStorage, and matched against a trip's steps by pure functions exposed on `window.LX` for tests. A Python validator guards the file before shipping.

**Tech Stack:** Vanilla JS in one HTML template, Python 3 build/validator scripts, Playwright (1.63, Chromium) for browser tests.

**Spec:** `docs/superpowers/specs/2026-12-21-last-stretch-notices-design.md`

## Global Constraints

- Offline-first: nothing here may delay first render or trip planning; the notices fetch starts after the page is up, failures are silent.
- `notices.json` is never cached by the service worker (it is not in `FILES`; the SW fetch handler then goes to the network).
- No new hosts for the app besides the site; Amap/Apple Maps/DiDi are opened by links, never called.
- Destinations go to map apps **by name**, never coordinates (a coordinate may be passed only as an Apple Maps search hint `sll`).
- Amap link: `https://uri.amap.com/search?keyword=<K>&city=<city zh>&callnative=1&src=linexpress`. Apple link: `https://maps.apple.com/?daddr=<K>&dirflg=w` (+ `&sll=lat,lon`).
- Pickup line: `地铁{站}站{X}口` (or `地铁{站}站` with no exit) only for metro/light-rail stations; railway stations, tram stops, ferry piers, bus terminals use the Chinese name alone (`广州南站`, `港澳碼頭`).
- Copy strings fixed by the spec: "Last stretch 最后一段", "Where I'm staying", "Save where you're staying", "Somewhere else", "Get a ride 打车", "Open DiDi 滴滴", "If DiDi doesn't open, open it yourself and paste the pickup.", "Needs mobile data. Your trip plan works without it.", Help tiles "Where I'm staying" and "Service notices", "Last checked <date>", "No notices right now", "Not checked yet — connect to the internet".
- Notices show on a route when active today **or starting within 7 days** (not-yet-active ones say "from 10 Jan"); open-ended (`to` empty) show for 30 days from `from`; Help lists current + next 30 days.
- Every notice needs `src` (https), `en` and `zh`. Nothing invented; an empty list is fine.
- Installed app fetches `notices.json` relative to itself; the single-file artifact uses `https://lineshpress.github.io/lin-express/notices.json`.
- "Where I'm staying" is stored only in localStorage (`lin-stay`) and only ever put into map-app links.
- Never put the owner's name/email in files; never a model id in commits or code.

## Review Focus

1. **A notice naming a station/line from a city pack that isn't downloaded** — the app must not throw; the notice simply doesn't match (Help may still list it by city). Test: Task 2 `notices.js` "unknown ids don't throw".
2. **First run offline, nothing saved; or fetch returns 404/HTML/bad JSON** — no banner, no error, Help says "Not checked yet — connect to the internet", and the saved copy is never overwritten by a bad response. Test: Task 2 `notices.js` "bad response keeps the saved copy".
3. **A months-old saved copy** — expired notices never show, on routes or in Help. Test: Task 2 expired notice case.
4. **Arrival at a railway station or ferry pier** — the pickup line is the plain Chinese name, no `地铁`, no exit. Test: Task 3 `LX.pickupLine` cases.
5. **"Where I'm staying" saved as spaces, or with characters like `&`/`#`/quotes** — whitespace counts as empty (shows the "Save…" link); links are URL-encoded and HTML-escaped. Test: Task 3 stay cases.

---

### Task 1: `notices.json`, validator, ship hook

**Files:**
- Create: `notices.json` (repo root) — `{"updated":"2026-12-21","notices":[]}` (starting content is Task 4)
- Create: `source/tools/notices.py`
- Create: `source/tools/test_notices.py`
- Modify: `.claude/skills/lin-express-ship/scripts/ship.sh` (run `python3 source/tools/notices.py` right after the data check; add `test_notices` to the Python test loop)

**Interfaces:**
- Produces: `load_ids(root: str) -> tuple[dict, set, set]` (station id → city code, line ids, city codes, from `source/data_base.json` + every `packs/*.json`); `validate(doc: dict, stations: dict, lines: set, cities: set, today: date) -> tuple[list[str], list[str]]` (errors, warnings); CLI `python3 source/tools/notices.py [path]` prints `notices ok (N)` and exit 0, or each error and exit 1; warnings printed, never blocking.

- [ ] **Step 1: Write the failing tests** in `test_notices.py` (plain `assert`s, prints `ok`, same style as `test_exits_places.py`), with `IDS=({'GZ:体育西路':'GZ','GZ:公园前':'GZ','SZ:罗湖':'SZ'},{'GZ1'},{'GZ','SZ'})` and a `good()` notice `{id:'gz1-x',from:'2027-01-10',to:'2027-01-15',city:'GZ',lines:['GZ1'],stations:['GZ:公园前'],kind:'closure',en:'…',zh:'…',src:'https://example.org/a'}`:
  - `validate({'updated':'2026-12-21','notices':[good()]},*IDS,today)` → `([],[])`
  - unknown station `'GZ:无'` → error mentioning `GZ:无`; unknown line → error; unknown city `'XX'` → error
  - `to` before `from` → error; bad date `'2027-13-01'` → error; empty `to` allowed
  - missing/blank `en` or `zh` → error; `src` `'http://…'` or missing → error; `kind` `'bad'` → error
  - duplicate `id` → error; missing `notices` list or `updated` → error
  - a station whose city differs from `city` → error
  - expired (`to` < today) → warning containing `expired`, no error
  - `load_ids('.')` has `'GZ:体育西路'` (city `'GZ'`), `'GZ1'`, `'XA'` (a pack city)
  - the repo's own `notices.json` validates with no errors

- [ ] **Step 2: Run** `python3 source/tools/test_notices.py` — Expected: fails (`ModuleNotFoundError: notices`).
- [ ] **Step 3: Implement** `notices.py` (`datetime.date.fromisoformat` for dates; a station's city is its record's `city` field, never the id prefix, since `R:`/`T:` ids have no city prefix). Create `notices.json`.
- [ ] **Step 4: Run** `python3 source/tools/test_notices.py` → `ok`; `python3 source/tools/notices.py` → `notices ok (0)`.
- [ ] **Step 5: Wire into ship.sh** and run `bash -n .claude/skills/lin-express-ship/scripts/ship.sh` → no output.
- [ ] **Step 6: Commit** `notices.json source/tools/notices.py source/tools/test_notices.py .claude/skills/lin-express-ship/scripts/ship.sh` — "Service notices: file, validator and ship check".

### Task 2: Notices in the app

**Files:**
- Modify: `source/template.html`
- Create: `source/tools/notices.js` (Playwright; served from repo root like `exits.js`)
- Modify: `.claude/skills/lin-express-ship/scripts/ship.sh` (add `notices` to the Playwright suite list)

**Interfaces:**
- Consumes: `notices.json` shape from Task 1.
- Produces (all on `window.LX`): `liveNotices(doc, today: Date, ahead: number) -> notice[]` (active or starting within `ahead` days, `to` empty ⇒ `from`+30 days); `routeTouch(steps) -> {st:Set, ln:Set, city:Set}` (stations of `ride/rail/city.ids`, `change.at`, walk-type `from/to`, `arrive.at`; lines of `line` and `change.to`; cities of those stations via `ST[id].city`, unknown ids ignored); `noticesFor(steps, doc, today) -> notice[]` (uses ahead 7); `stepNotices(step, list) -> notice[]` (those naming one of that step's lines or stations; city-wide excluded); `noticeHTML(n, today) -> string`; `NOTES` (the saved `{t, doc}` or null). Storage key `lin-notices`.

- [ ] **Step 1: Write the failing test** `notices.js`: context `{...devices['iPhone 13'],deviceScaleFactor:1,serviceWorkers:'block',timezoneId:'Asia/Shanghai'}`, `c.clock.setFixedTime(new Date('2027-01-08T10:00:00+08:00'))`, `p.route('**/notices.json', …)` fulfilling a test doc with:
  `a` closure line `GZ1` 2027-01-05..2027-01-12; `b` station `GZ:东山口` 2027-01-11..2027-01-13; `c` city-wide `SZ` 2027-01-01..2027-01-31; `d` line `GZ1` 2026-12-01..2026-12-31; `e` line `GZ1` 2027-01-28..2027-01-30; `f` line `GZ3` today; `g` station `XA:钟楼` (pack not downloaded) today.
  Assertions (each an `ok(...)`, `ERR []` at the end like the other suites):
  - route 体育西路 → 公园前 (list view): `#res .notice` texts include `a` and `b` (with `from 11 Jan`), not `c`,`d`,`e`,`f`,`g`
  - the GZ1 ride step `li` contains a `.notice` for `a` and `b` (passed-through station)
  - step-by-step view (`easy`): first card shows `a` and `b`
  - a source link `a[href="https://example.org/a"]` with text `source`
  - Help → Service notices lists `a`,`b`,`c`,`e`,`f`,`g` grouped by city name, not `d`; shows `Last checked`
  - `localStorage['lin-notices']` holds the doc
  - reload with the route returning 404, then with `text/html` body: banners still show from the saved copy, no page errors
  - a fresh context offline (`route.abort()`), nothing saved: route renders with no `.notice`, Help says `Not checked yet — connect to the internet`
  - `LX.routeTouch(LX.stepsOf(...))` for the trip contains `GZ:农讲所` and `GZ1`
- [ ] **Step 2: Build and run** `python3 source/tools/build.py >/dev/null && node source/tools/notices.js /tmp/claude-0/s/768434247791/scratchpad/shots` with a server on 8765 — Expected: ✗ lines (no `.notice`), non-empty fail list.
- [ ] **Step 3: Implement** in `template.html`:
  - functions above near the exits block; `noticeHTML` → `<div class="gapnote notice" role="note">⚠️ ${esc(en)} ${esc(zh)}${notYet?' (from '+d MMM+')':''} <a href="${src}" target="_blank" rel="noopener">source</a></div>`; `.notice` reuses `.gapnote` (no new style needed beyond `.notice a{white-space:nowrap}`).
  - `loadNotices()`: `fetch(NURL,{cache:'no-store'})`, accept only JSON with an array `notices`, then save `{t:Date.now(),doc}` to `lin-notices`, set `NOTES`, re-render the result if one is showing (`render(true)`) and the Help section if open. `NURL = /github\.io$|^localhost$|^127\./.test(location.hostname) ? 'notices.json' : 'https://lineshpress.github.io/lin-express/notices.json'`. Called once after first render via `setTimeout(loadNotices, 0)` and from the existing `poke`/`online` hook (rate-limited the same way).
  - `render()`: all `noticesFor` banners right after the `.sum` block in both views; `stepLi`/`cardHTML` append `stepNotices(step, hits)` for that step; easy view's first card carries all hits.
  - Help: tile `data-h="notices"` (📣 "Service notices", "Closures, new stations and holiday hours") and `#h-notices` filled by `renderNotices()` in `openHelp` (like `renderGaps`): grouped by `CITY[code]`, each with dates and the banner text, `Last checked <date>`; empty states per the spec.
- [ ] **Step 4: Run** the same command — Expected: all ✓, `ERR []`. Also `node source/tools/feat.js <shots>` and `node source/tools/test3.js <shots>` still `ERR []`.
- [ ] **Step 5: Add `notices` to ship.sh's Playwright list; commit** template, `notices.js`, ship.sh — "Service notices in the app: route banners and Help".

### Task 3: Last stretch card and "Where I'm staying"

**Files:**
- Modify: `source/template.html`
- Create: `source/tools/stretch.js` (Playwright)
- Modify: `.claude/skills/lin-express-ship/scripts/ship.sh` (add `stretch`)

**Interfaces:**
- Consumes: `placeExit(id, place)`, `selPlace.to`, `ST`, `LN`, `CZ`, `stZh`.
- Produces (on `window.LX`): `amapURL(q: string, cityZh: string) -> string`; `appleURL(q: string, ll: [lat,lon]|null) -> string`; `pickupLine(id: string, exit: string|null) -> string`; `stayGet() -> string` (trimmed, '' if none); `staySet(v: string)` (trimmed; empty removes `lin-stay`); `stretchHTML(id: string, place) -> string`; `bindStretch(root)`.

- [ ] **Step 1: Write the failing test** `stretch.js` (same harness as `exits.js`):
  - `LX.pickupLine('GZ:公园前','D')` === `地铁公园前站D口`; `('GZ:公园前',null)` === `地铁公园前站`; `('GZ:广州东站','A')` === `地铁广州东站A口` (metro name already ending 站 isn't doubled); `('GZ:广州南站',null)` metro ⇒ `地铁广州南站`; `('R:广州南','B')` === `广州南站`; `('T:港澳碼頭','A')` === `港澳碼頭`; an exit `'B1/B2'` ⇒ `B1口`; a tram-only station (pick one from `LX.ST` whose lines are all `kind==='tram'`) ⇒ `stZh` name, no `地铁`
  - `LX.amapURL('汉庭&酒店#1','西安')` === `https://uri.amap.com/search?keyword=%E6%B1%89%E5%BA%AD%26%E9%85%92%E5%BA%97%231&city=%E8%A5%BF%E5%AE%89&callnative=1&src=linexpress`
  - `LX.appleURL('大雁塔',[34.2,108.9])` === `https://maps.apple.com/?daddr=%E5%A4%A7%E9%9B%81%E5%A1%94&dirflg=w&sll=34.2,108.9`
  - plan 体育西路 → `Canton Tower` (a place): list view arrive item has `.stretch` with "Last stretch 最后一段", "Walk to Canton Tower", Amap href containing `keyword=%E5%B9%BF%E5%B7%9E%E5%A1%94` and `city=%E5%B9%BF%E5%B7%9E`, the pickup text `地铁广州塔站…`, "Save where you're staying" link, "Needs mobile data"
  - station-only trip (体育西路 → 公园前): no "Walk to" row; pickup `地铁公园前站`
  - `LX.staySet('   ')` ⇒ `stayGet()===''` and no stay row; `staySet('Hotel "A" & <b>')` ⇒ stay row shows the text escaped (no `<b>` element), links encode it
  - Help → Where I'm staying: type, Save ⇒ `localStorage['lin-stay']`; Clear removes it; the "Save where you're staying" link opens that section
  - typing in "Somewhere else" updates both buttons' hrefs
  - Copy button: `navigator.clipboard.writeText` called with the pickup line (stub it in an init script), toast "Copied"
  - DiDi link `href` starts with `diditaxi://`; the help line text present
  - step-by-step view: last card has `.stretch`
  - the share text is unchanged (still `Arrive at …`, no "Last stretch")
- [ ] **Step 2: Build and run** `node source/tools/stretch.js <shots>` — Expected: fails (`LX.pickupLine is not a function`).
- [ ] **Step 3: Implement** the functions; the card's rows per the spec layout (`<section class="stretch">`, rows `.sx` with anchor buttons `class="btn ghost"` `target="_blank" rel="noopener"`); metro = station has a line of kind `metro` and no `kind==='rail'`/`term`; name for maps = `place.zh||place.en`; `sll` = `ST[id].ll`; city = `CZ[ST[id].city]`; exit = first of `placeExit(id, place)[0].split('/')`. Append `stretchHTML(S.id, selPlace.to)` after `exitsHTML` in the arrive branches of `cardHTML` and `stepLi`; call `bindStretch` from `bindActs`. Help tile `data-h="stay"` (🛏️ "Where I'm staying", "A hotel, hostel, flat or friend's place for the last stretch") with input, Save, Clear and one line: "Saved on this phone only. Used to open Amap or Apple Maps at the end of a trip." The card's "Save where you're staying" link opens Help → stay.
- [ ] **Step 4: Run** `stretch.js`, `exits.js`, `feat.js`, `mob.js` — Expected: `ERR []` each.
- [ ] **Step 5: Add `stretch` to ship.sh; commit** — "Last stretch: Amap, Apple Maps, DiDi pickup and where I'm staying".

### Task 4: Starting notices, monthly check, skills, ship

**Files:**
- Modify: `notices.json`, `.claude/skills/lin-express-handbook/SKILL.md`, `.claude/skills/lin-express-ship/SKILL.md`
- Modify: scheduled task `trig_01MjpfocYXGcmqLtDRb7JZEw` prompt (via `update_trigger`)

- [ ] **Step 1: Research** (WebSearch, standard) closures/openings/holiday timetables for the app's cities from today to ~6 weeks (New Year's Eve 2026 extended service, Spring Festival 2027 timetables, new lines opening late Dec 2026). Add only notices with an official or reputable source URL and exact ids from `LX`/data. None verifiable ⇒ keep the empty list.
- [ ] **Step 2: Run** `python3 source/tools/notices.py` — Expected: `notices ok (N)`.
- [ ] **Step 3: Skills:** handbook gets a "Service notices" section (file, fields, validator, owner approves every notice, remove expired); ship skill lists the two new suites and the validator.
- [ ] **Step 4: Monthly task:** append to its prompt: search the web for the next ~6 weeks, list "Suggested notices" each with a ready-to-paste JSON object and its source, plus expired notices to remove; report only.
- [ ] **Step 5: Commit** notices/skills — "Starting notices and monthly notice drafting".
- [ ] **Step 6: Final review** (opus, code-reviewer template), one fix pass, then `bash .claude/skills/lin-express-ship/scripts/ship.sh --push` — Expected: green and live `sw.js` version matches; then update the artifact.
