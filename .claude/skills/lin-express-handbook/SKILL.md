---
name: lin-express-handbook
description: The working handbook for Lin Express, the offline China metro and train guide (this repository). Read it at the start of ANY work in this repo — a feature, a fix, a new city, data, maps, places, exits, help text, the monthly update check, or a question about how the app works — and again after a context reset, before touching code. It holds the owner's standing decisions, how they like to work, the build and test commands, data-source quirks and the mistakes that have already been made once.
---

# Lin Express handbook

Lin Express is an installable web app (PWA): an offline guide to every metro, tram and intercity train in mainland China
plus Hong Kong and Macau. Live at https://lineshpress.github.io/lin-express/ (GitHub Pages, repo `lineshpress/lin-express`),
also kept as a private claude.ai artifact. The owner uses it on a Samsung Android phone (since Dec 2026), travelling; friends and family also on iPhones.

## The owner's standing decisions

Honour these without re-asking; they were each decided deliberately.

- **Coverage:** every mainland province and city with a metro or tram, including municipalities (Chongqing etc.).
  **Taiwan is excluded.**
- **Built in:** Guangdong (Guangzhou, Shenzhen, Foshan, Dongguan…), Hong Kong and Macau. Everything else is a download,
  per city or per whole province, offered when someone searches for it, in first-run setup and in Help → Downloads.
- **Official maps are never replaced.** A system map from an official metro source stays, even if a community map looks
  newer. Community maps (Rail Map Painter gallery) only fill cities without an official one.
- **Data sources:** keep both Overpass and Geofabrik (OpenStreetMap), alongside Wikidata/Wikipedia/QLever/Overture.
- **Online features** were discussed and not built: the app's appeal is that it works offline. Anything that needs a
  connection must degrade gracefully and must not be required to plan a trip.
- **Places the app doesn't know** are handed to Amap (高德), not guessed: Help → "Finding a station" leads with
  "Not in Lin Express? Search it in Amap".
- **Update names:** the first named release is **Beta 1.0**. Something new to try is the next `X.Y` (Beta 1.1); fixes and small improvements are `X.Y.Z`
  (Beta 1.1.1). It becomes "Version 1.0" only when the owner says so. After a big one the What's new page opens if the person tapped Update, else a card on
  Route; after a small one a single line. Feedback goes by email to the owner (their wish): the app opens the person's
  mail app with the message written and addressed, and never sends anything by itself.
- **Permissions and tools:** the owner has said "if you need any permissions just ask; I'm down for anything that'll
  improve the app and your workflow and speed". Propose access, tools or environment changes that would help — briefly,
  with the reason — rather than working around a block silently.

## How the owner likes to work

- **Plain English.** They read on a phone and aren't a developer. Say what changed for a traveller, not which function.
  No jargon unless explained in a few words. Lead with the outcome.
- **Big pieces of work:** brainstorm → short design → plan → build it yourself in this session (TDD, a failing test
  first) → **one independent review at the end** by a fresh reviewer on the most capable model → one fix pass → ship.
  They chose this ("Method 1") over a reviewer per task. Small fixes: just do them test-first and ship.
- **Rulings:** when you decide something on their behalf, list it at the end with what it costs if wrong. List small
  issues you chose not to fix as "deferred minors". They read and approve these.
- **Done means live:** finished work goes to the live site and the artifact (lin-express-ship skill) — they asked for
  that, so no extra question for a change they requested. Ask first before removing features or data, or for anything
  they didn't ask for.
- **Bugs:** when they report one, look for the whole class (e.g. "are there more stations like Zhangjiajie that can't be
  routed to?") before fixing the one instance.
- **Wording for the artifact:** "created/updated the artifact", never "published".

## The repo in one minute

`source/README.md` is the detailed map (adding a city step by step, every tool, credits). Essentials:

- `source/template.html` (HTML and JS), `source/looks.css` (the stylesheet) and `source/intro.css` (start-up animation,
  first-run setup) — the whole app. Built by `source/tools/build.py` into `index.html`, `sw.js`,
  `packs/*.json`, `source/data_base.json` and the single-file `source/build/lin-express.html` (gitignored; the artifact).
- Data pipeline: `source/tools/build_region.py` → `source/data_region.json` (everything routable) → `build.py` (runs
  `build_packs.py`) → built-in data + one pack per city + `packs/CNR.json` (national trains).
  Run `build_region.py` before `build.py` whenever city lines, places, exits or `pack_meta.py` change.
- `source/tools/pack_meta.py` — downloadable cities: province, fares, hours, tips, maps, and per-city `fix` corrections
  that survive refreshes. `source/tools/places.py` — hand-written places (they always win over downloaded ones).
- Downloaded data, regenerated by scripts — fix the script, never hand-edit: `source/exits_osm.json`
  (`osm_exits.py`, OpenStreetMap entrances + Overture streets), `source/places_auto.json` (`wd_places.py`, Wikidata),
  `source/cities/*.json` (`add_city.py` / `osm_city.py`).
- Maps: masters `source/maps/*.jpg` → published WebP (`maps/NAME.webp` + `NAME-pre.webp` preview, and `packs/maps/`)
  by `webp_maps.py`, called from `build.py`; it skips unchanged maps using `.sources.json` and prunes stale files.
- **Station positions** come from OpenStreetMap's stops, line by line: `station_pos.py` writes `source/coords_true.json`, and `build_region.py` prefers it when another
  source is over 200 m off. Positions in Wikipedia and Wikidata were often read off Chinese maps, which are shifted (Amap 600 m, Baidu 1.2 km); a phone's are not, so
  "nearest station" was wrong at 1 in 5 exits in Shenzhen. Never paste a position from a Chinese map. `station_pos.py --check` (part of the data check) stops a release
  with a station over 350 m from its line's stop, two on one spot, or one English name twice on a line. After a new city, line or position: `build_region.py`,
  `station_pos.py`, `build_region.py`, then `osm_exits.py --new-streets` and `wd_places.py --cached`, and `build_region.py` once more.
- **Links** (`LINKS` in `region_lines.py`) join entrances, not platforms (`door()` in the template): being early and waiting count only when a train follows. Test: `ends.js`.
  A big city with two railway stations needs an `xfer` link, or people with only the train download are sent round half of China; a new train line or station: run `long.js`
  (busy trips against their real times) and add its usual times there. A railway station without a metro near a metro line gets a `taxi` link.
- Walks between two metro stations under 300 m apart are found by position; longer ones that people really use (Central – Hong Kong station, Tsim Sha Tsui – East) are named in `LINKS`.
  When positions change, compare the links before and after: 15 vanished once, four of them real. `AIR` in the template keeps airport lines with their own high fare
  (Airport Express, Beijing's Capital line) out of trips that don't start or end at the airport; a new line like that goes there.
- Station names in run-together pinyin (Guanggushengwuyuan) are what the signs show in Nanjing, Tianjin, Shenyang, Suzhou: don't "tidy" them.
- Two stations of a city with the same name, far apart, need two names (`rename` in `pack_meta.py`: 光谷大道 and 光谷大道（有轨电车）); `build_region.py` stops when they don't have them.
- Caches in `source/.cache/` are gitignored: a fresh session starts without them.

## The look

One look, the owner's pick after an eye test and samples: a station sign. The design is
`docs/superpowers/specs/2026-12-24-station-sign-look-design.md`; the look before it is on the branch `old-design`. Rules:

- **Station boards are separate cards, and the line that joins them stays outside them.** It never crosses a board.
- Settings live behind the gear, each with every option kept: text size (`lin-text` s m l), corners (`lin-corners` crisp soft
  round), map (`lin-map` behind top end), connecting line (`lin-line` side gap), light or dark (`lin-theme`), Easy view
  (`lin-easy`). They are applied before the first paint. Text size is a `zoom` on the words, never on maps or the bar.
- Searching opens a small popup under the field, never a full-screen menu; recent trips are always in view.
- The map can always be dragged, pinched and tapped.
- **Back on Android closes what is on top** (`LAYERS` above "boot" in template.html, a `CloseWatcher`; browsers without it work as before). Anything new that opens
  over the page (page, popup, sheet) needs a line there, top one first, and its Escape handler calls `preventDefault()`, or one press closes two things. Tests: `small.js b1`.
- The top bar is `--H` high (62 px, 48 on a phone held sideways, where the map also moves beside the form): use the variable, never the number.
- Themes (`lin-skin`, drawings `lin-pic`) live in `source/tools/themes.py`; "Original" is the default. They have their own page (gear → Themes) and are in the first-time set-up.
  `lin-pic`: `bar` (default, in the 62 px bar), `tall`, `fold`, `banner`, `off`. Folding is `position:sticky` (`--E` in `looks.css`); never let a script move the page.
  Settings that belong together get their own page: the gear must fit 390 x 740 without scrolling (`sign.js t2`) Station boards (`--sign`) stay dark in every
  theme; only the top bar has its own colour (`--head`). A new theme needs light and dark, a drawing, a name in `SETUI` and `LXSETS`, and `themes.js` ok.
- Colours are variables, set only in the first two blocks of `looks.css` and in `themes.py`. Metro line colours come from the data (`lcss()`),
  and are lightened in dark (`lite()`); never theme them.
- Labels must be able to grow and wrap: the app is also in Simplified Chinese, and Khmer (longer words) may follow.

## Languages

- The English text is the key; `source/lang/zh.json` holds the Chinese. In code write T`Ride ${n} stops` (key `Ride {0} stops`),
  `Td(text)` for text from the data, `one(s)` where there is room for one name, `lnm(l)` for a line's name. Anything without
  Chinese shows in English, never blank.
- After ANY change to wording, a note, a tip or a new city: `python3 source/tools/lang.py` lists what has no Chinese yet and
  `--check` must print `ok` (the ship script stops otherwise). Usual wordings (ride-code text, map credits, "Some Line 1 trains
  run to ...", rail lines, popular trips) are translated by `pattern()` in `lang.py`, so check there before adding a line by hand.
- `node source/tools/lang.js` looks for English left on every screen and in a trip in every city.
- Owner's rulings: station names keep both English and Chinese in the Chinese version; one name only where English also shows
  one. HK and Macau names stay in Traditional characters. The app is still called Lin Express.
- The fare text has an English form that code reads (`fareText(tr,true)`); don't translate that one.
- Search compares names in simplified characters (`source/lang/t2s.txt`), so 铜锣湾 finds 銅鑼灣; what is shown stays as it is.
- Exits known only in English (Guangdong, Hong Kong) show in Chinese what the exit sign says: `source/exits_zh.json`, written by
  `exits_zh.py` from the stations' Chinese Wikipedia articles, exit by exit. `+` in front = the article has only the sign, so the English
  stays behind it. An exit whose street differs from the English list is left out; `SAME`/`NOT` in the script are the ones looked at by
  hand. Stations share names (there are two 东平 37 km apart): the article must lie within 2.5 km. After a new exit list run
  `exits_zh.py -v` (`--fresh` downloads again), read what it lists, then `build.py`, then `test_exits_zh.py`.
- For the rest, the older way: Chinese in front when the OpenStreetMap entrance with the same letter is on that same street, or
  the text names a landmark in `LAND` (lang.py). Never replace the English there: the nearest mapped street is often another one.
- Guide (`openGuide`, `rideCard`): one card per ride, swiped; nothing to press at a stop (the owner's words). "Right train?" stays on the card, never folded,
  and so does a line's note about expresses, branches or short runs (`trainNotes`): an express that skips the first stop is still the right train.
  The clock (`lin-clock`) is optional and only an estimate: always say "about". Tests: `guide.js g1`.
- Cities: `cityPick` makes the button, the pinned cities and the one shared list (`#cpop`) on Maps, Lines and the full-screen map (`lin-pins`, `lin-cities`, `lin-city`).
  Never go back to a row of 50 buttons. Tests: `g2`.
- Route map: `setVB` runs on every finger move. It must only touch what is on the screen (`g3` counts the changes with every city downloaded).
- Khmer is OFF until a relative of the owner has checked it. The draft is `source/lang/km-draft.json` (not used by the app) and
  the sample artifact "Lin Express language sample"; leave both as they are.

## Train times, fares and which trains exist

- Every national (and Guangdong) railway carries `at` (minutes per stop) and `yu` (yuan per stop), worked out by `rail_cn.py: table()` from published timetables:
  `source/rail_times.json` (`[trains a day, fastest, usual, slowest, 2nd class fare]` for each pair of stations), written by `rail_times.py --save` from the pages of
  trains.ctrip.com it has read. "Usual" = a third of the trains are this quick. Never type a time by hand unless no page has it (`TIMES`, `FARES`, with the source).
- To add or check trains: `rail_times.py guangzhou-liuzhou` (pinyin of the two cities, at most 2 processes, one page per 2 s; the site is sometimes slow: run it in the background),
  then `--save`, a line in `SERVICES` (stops in order, `every` = 16 hours / trains a day), its Wikipedia title in `_R` of `line_status.py`, Chinese for its name and note.
- Two railways between the same two stations (Shantou – Shanwei): put the pair in `OTHERWAY`, or its times pull the clock of the wrong one.
- Checks: `test_rail_times.py` (every railway against every published time and fare, no jumps, no zigzag), `long.js` (every pair with 8 trains a day or more, as the app plans it).
  Both only know pages that were read. `gaps.js` looks for what nobody read: stations on no line together where the app takes far longer than the distance explains. Most are
  true gaps on the ground; look the likely ones up. Run it after adding a railway or a station. (It found Shangrao – Fuzhou, 68 trains a day, shown as 5 hours.)
- Waiting: before the first booked train at most 10 minutes count (`seatWait`: people come for their train), between two trains half the interval, at most 45 (`waitOf`).
  A line with a few trains a day only drops in the order of the ways (`rareOf`); that is never part of the time shown.
- Tickets to or from Hong Kong West Kowloon have a price of their own (`railFare`).

## Trips with several stops

- The owner finds a screen that grows with every stop confusing and ugly: show each place once, one trip at a time, and keep the Route tab the same height. A back button never adds a stop.
- `FS` lists the fields (From, stops, To), `pts()` / `setPts()` read and write all places, `newTrip(places)` starts over. `sel.from` / `sel.to` are only the two ends of the form.
- **Everything that draws a trip reads `tv`** (the trip in view: from, to, places, time), never `sel`. With more than two places `usePlan()` fills `plan` (one entry for each trip) and `render()` sets `tv` from
  `plan[planAt]`. `boardOn` = all trips on the board, `listOn` = the list is open, `planDone` = finished trips. A trip whose start isn't known (no stay given) has `tv.loose`.
- "Next trip" and the board only look. A trip is finished when the guide's Finish is pressed, or with "Leave now" on a later trip; finishing one finishes those before it.
- `goTrip(i)` changes the trip in view and calls `store()`; `save()` also writes Recent. Saved under `gzsz-metro`: from and to stay the ends, `via`, `stay`, `at`, `done` are extra, so older versions can still read it.
- The map: `#route` holds the lines (other trips at .28), `#pins` the numbers; it stays still between trips unless the one in view would be shorter than 40 px.
- Trip links: `#GZ.Tiyu-Xilu_GZ.Canton-Tower` = city code + English name in letters and dashes, plus the line when two stations share a name. **Renaming a station in English breaks old links to it**, so don't do it without a reason.
  `readLink` also looks in the names of cities that aren't downloaded. A link skips the start-up animation and the first set-up.
- Links with only a destination: `#_GZ.Canton-Tower`, a `_` in front and exactly one place. From stays empty (also after a restart), the card asks where they start, and the map shows below the form with that place marked (`lone()`: only one place chosen; in Easy view the map stays behind its button).
  The "Plan how to get here" button of the owner's travel website uses them (since Beta 1.1.4): **the format must keep working**. One place without the `_` is a link that was cut off and stays refused. `LX.linkOf([id])` in the browser console gives the link of any station.
- Tests: `node source/tools/stops.js SHOTS [c l b m e t r w k h v a x y]`.
- **Shelved, do not delete:** layout C, a numbered map with a row of swipe cards (one per trip). The owner likes the cards but they add scrolling, so C may come
  back one day as an option. The working copy is the sample artifact "Stop layout samples"; leave it as it is.

## By car: DiDi first

- The owner: street taxis have become rare in China and people book a car, so **say "DiDi"** (Chinese: 打车, which covers both); in Hong Kong and Macau say "taxi" and leave the DiDi button out.
  Someone who booked doesn't need to show the driver anything: the name is there to copy into DiDi, Amap opens with it searched, and "Taking a street taxi? Show the driver" is the small line below. One piece of code
  makes that card everywhere: `carHTML(id, place)`, `carTo` (the name), `cabCard` (the full screen for a driver). City tips that only say how long a taxi takes stay as they are.
- The tip under a trip (`taxiOf`, `taxHTML`, `openTax`): only when the quickest way by train still takes 45 minutes more than the car **and** twice as long, up to 45 km, on the same side of the border, and not over open water
  (`WATER`: the mouth of the Pearl River, the strait before Hainan). Of nearby train stations about 1 pair in 5 gets it, of metro stations 1 in 60. The time by car is our own estimate (`taxiMin`), so always "about".
- The popup says why, and the map moves closer with a dashed line (the owner's choice); it stands above the menu so that the map stays in view and movable. Not on the board; in Easy view on the first card only.
- The 45 minutes and “twice as long” are real times (with the wait), not the weights the planner uses to prefer fewer changes. Closing the popup never moves the page. In Hong Kong the railway is 港鐵, not 地铁.
- Tests: `node source/tools/taxi.js SHOTS [r p m s w e g b v]`. Samples: "Taxi tip …" and "DiDi tip sample" artifacts; leave them as they are.

## Updates (What's new) and feedback

- `source/news.json` is the list of releases, newest first, English and Chinese side by side; `source/tools/news.py` explains the format, checks it, and holds the
  pictures of the cards (`PICS`). `build.py` puts it in the page and writes `/news.json`, which the version *before* reads from the waiting version's cache to
  say "Beta 1.1 is ready · What's new". An old app shows only its words, so nothing new in `PICS` or the CSS can break it; don't rename the fields.
- What a phone has seen: `lin-news` (last version; `0` = used the app before names; `off` = tests). `lin-upgo` (session) = tapped Update. New to the app: no news, but the card "New here?" (next point).
- **"New here?"** (`source/first.json`): what the app can do, for people who are new to it: a card after the set-up, inside the card of a trip a friend sent when that is the first visit, and the first tile in Help. `lin-hi`: `1` = not looked at,
  `0` = opened or closed, nothing = used the app before there was one. **Every big update (X.Y) needs a look at this page:** `news.py` stops the build until `for` names it. Swap a card rather than add one (4 to 7). Why it is like this: `docs/superpowers/specs/2026-12-25-new-here-design.md`.
- Pressing Back in a test is `keyboard.press('Escape')` (it closes the top layer like Android's Back); `history.back()` leaves the page.
- The other suites set `lin-news` to `off` or go through the first-time set-up (no news there), so a new entry never moves what they measure. `news.js` uses a list of its own, except for the text of Beta 1.0.
- Feedback (`fb…` in template.html): a `mailto:` link to `FBTO`, put together in the code so that address collectors don't find it as text: never write the
  address out in the repository. What is shown is exactly what is sent; the address the person stays at is never in it; the draft stays on the phone (`lin-draft`).
  From under a trip that trip is added; from Help it is only offered (it may be the example trip).
- Text for the owner's friends: short, what they can do now, no code words. Chinese in the same entry.

## Build and test

Use the lin-express-ship skill to build, test and release — it runs all of this in one script. For a single check:

```bash
python3 source/tools/build_region.py && python3 source/tools/build.py
python3 -m http.server 8765        # from the repo root, in the background; many tests need it
node source/tools/exits.js /tmp/shots       # any suite: taxi stops ends test3 mob feat packs dlui updbtn maps swfirst exits notices stretch opening stepfree sign lang guide themes news
bash .claude/skills/lin-express-ship/scripts/suites.sh sign mob     # several side by side; no names = all of them, about 2 minutes
python3 source/tools/test_exits_places.py   # and test_exits_zh.py, test_webp_maps.py, test_notices.py, test_news.py, test_line_status.py, test_rail_times.py — print "ok"
python3 source/tools/line_status.py         # has every line and station proof that it is running?
python3 source/tools/notices.py             # checks notices.json
node source/tools/searchcheck.js            # every station findable, downloaded or not
python3 source/tools/audit.py               # network reachability
node source/tools/long.js                   # busy train trips against the timetable; gaps.js: railways the app doesn't know
node source/tools/citytrips.js XA "钟楼>北客站"   # plan real trips in a city with the real app
```

- Always pass a screenshot folder to the Playwright suites — without one, some write PNGs into the repo root
  (`pk_*.png`, `dl_*.png`, `maps_*.png`, an `undefined/` folder). Never commit those.
- A suite passes when it prints `ERR []`. A long-running background `http.server` gets killed at the session's time
  limit — restart it if tests suddenly can't connect.
- Data changes: run the lin-express-data-check skill too.

## Git and release

- The live (default) branch is literally named `main-/-(root)` — quote it: `git switch "main-/-(root)"`.
  Pushing it deploys the site. Bigger work goes on a feature branch, fast-forwarded onto it when done.
- Commit as `git -c user.name="Claude" -c user.email="noreply@anthropic.com" commit`, ending the message with the
  attribution lines from this session's system instructions. Never put a model name in commits or code.
- Push with `git -c push.negotiate=true push origin "HEAD:refs/heads/main-/-(root)"`, retrying on network errors.
  A Stop hook reminds you about unpushed commits.
- Artifact slug: `e144384b-349f-467d-a61e-017b166c7313` (details in the ship skill).

## Data sources: what works from this cloud

Read `references/data-sources.md` before fetching anything — it lists which services answer, which refuse this machine
(zh.wikipedia and QLever's Wikidata endpoint rate-limit it), the queries that work, and how each tool caches.

## The checks on the 1st and the 15th

Agreed with the owner on 25 December 2026. Two scheduled tasks, each in a fresh cloud session at 20:31 Shanghai time ("Lin Express monthly update check" on the 1st, id
`trig_01MjpfocYXGcmqLtDRb7JZEw`, and "Lin Express mid-month check" on the 15th). What they do, step by step, is in the tasks themselves: read it with get_trigger, change it with update_trigger.

- **1st, the thorough one:** `update_check.py` (OpenStreetMap, exits, places, map gallery, `line_status.py` on fresh Wikipedia pages), the data check with `--fresh`, all train times again
  (`rail_times.py --again`), service notices for the next six weeks, and a sixth of the cities in turn (metro travel times, exits, places).
- **15th, the light one:** openings and closures, `again` dates, service notices, and a few less frequent direct trains.
- **They prepare, the owner decides.** Fixes with a source are tested (`ship.sh` without `--push`) and pushed to a branch `check-YYYY-MM-DD`, never to `main-/-(root)`, which is the live app. The owner answers
  in the conversation of that check; only then is it released. A new check goes on from the newest `check-*` branch that isn't live yet, so nothing is lost or done twice.
- A fixed list, no open-ended hunt, no features, no change of looks, no replacing of official maps. Nothing found: one line, no message to the owner.
- `rail_times.py --save` writes only when all pages were read (`source/rail_pages.txt`, half an hour): it refuses a part, which would wipe the other times.
- After a release: `update_check.py --cached --accept` records the new baseline (`source/update_known.json`; a new difference needs a reason there under `why`) and confirms the lines.

The environment's setup script installs pyarrow, pypinyin, opencc-python-reimplemented and WebKit.

## Is it running? Every line and station needs proof

The owner asked for this in December 2026, after the app turned out to send people to about 40 stations that were shut or had never opened (Guangzhou Airport South for seven months), and to lack more than 50 open ones.

- **A line or station goes into the app only with proof that people can use it today**, and comes out the day it can't. Drawn on a map, in OpenStreetMap, or in last year's plan is no proof.
- `source/line_status.json` is the register and `source/tools/line_status.py` the check (its first lines explain every part). It is part of every release: no proof, no release. Never get past it by
  writing an answer you haven't looked up. An answer says why, from where and when.
- What stops a release: a sign on a line's Wikipedia page without an answer (grey row, 暂缓开通, 停用 …), `+` a station in its table that the app lacks, `?` a table that couldn't be compared (do it by hand),
  something that opened or closed according to the year's list, anything from `shut` in the app, a date in `again` that has come, a line not confirmed for four months, and a difference from OpenStreetMap without a reason (`why` in `update_known.json`).
- **When `again` stops a release:** look the thing up. If it's open: add it, and drop the date. If not: a new date. `again` is also the list of what to add next.
- A station that is shut goes under `shut`, so that it can't come back with the next import. Take it out of there when it opens.
- Wikipedia is late with small lines that stop: **search the news every month** for trams, Sky Shuttles and trackless trams (停运, 暂停运营). Lines without a page of their own (13 of them) are confirmed only that way: put the date and source under `lines` yourself.
- An airport, museum or railway station that moves is the same kind of mistake: look at `places.py`, the `tips` in `pack_meta.py` and `LINKS` too.
- It lowers the risk, it is no promise: say "checked on …", not "always right". Closures of a day or two are notices, not data.

## Service notices and the last stretch

- `notices.json` (repo root, served at `https://lineshpress.github.io/lin-express/notices.json`) lists closures, new
  stations/lines and holiday timetables: `{"updated","notices":[{id,from,to,city,lines[],stations[],kind,en,zh,src}]}`.
  `kind` is closure | opening | hours | other; `to` empty = open-ended (shown 30 days from `from`); `lines`/`stations` are
  the app's own ids (empty both = city-wide, shown on every route in that city — use sparingly).
- Every notice needs a real source (`src`, https) and English and Chinese text. **Never invent one; an empty list is
  fine.** The owner approves each notice before it ships (the checks on the 1st and 15th put them on their branch). Remove expired ones when
  adding new ones (`notices.py` warns about them). When you add stations, remove the notice that says they are "not in Lin Express yet" in the same update.
- `python3 source/tools/notices.py` checks ids, dates, languages and sources; the ship script runs it. The app fetches
  the file network-only after start and when back online, keeps the last copy (localStorage `lin-notices`), and filters
  by the phone's date, so old copies never show expired notices.
- The arrival card ("Last stretch") hands over by name to Amap/Apple Maps (never coordinates: WGS-84 vs GCJ-02) and
  gives a Chinese pickup line for DiDi. "Where I'm staying" is saved only on the phone (localStorage `lin-stay`). DiDi's
  `diditaxi://` link is not publicly documented — if the owner reports it doesn't open DiDi, the copy line still works.

## Exits: step-free flags and where exit lists come from

- Exit lists: hand-made (Wikipedia, `exits_cache.json`; corrections in `EXFIX`, build_region.py, only when two sources agree) win for Guangdong/HK/Macau; every other station with at least two
  lettered OpenStreetMap entrances gets an OSM list (`exits_osm.json`, built-in cities included since Dec 2026).
- `osm_exits.py` also writes `source/exits_step.json` `{station: {letter: 1|0}}` from the entrance's own tags:
  1 = `wheelchair` yes/designated or `elevator` yes/only (step-free); 0 = `wheelchair=no`; `limited` = not known
  (often a staff-run stair lift). Several entrances with one letter: 1 if any of them is step-free, 0 only if all have steps. Matched to any exit
  list by exact letter; the app shows "♿ step-free" / "steps" and, on trips starting at a railway station (or the metro
  station linked to one), pier or airport, "With luggage? Exit X is step-free ♿". Street tram / light-rail stops never take
  an entrance when a metro station is within 600 m (they used to grab MTR exits in Central). Never infer from nearby `highway=elevator` nodes (platform or mall lifts).
- `osm_exits.py --entrances` re-downloads entrances (and their tags) but reuses the saved street names; then run
  `--new-streets` if new entrances need a street. QLever answers 429 after a burst of queries: wait ~5 minutes.

## Lines that open (or close) on a date

A line can carry `open` and/or `shut` (ISO time with offset, e.g. `2026-12-30T12:00:00+08:00`), set in
`build_lines.py` (Guangzhou/Shenzhen) and passed through `build_data.py` / `build_region.py`. When the app starts it
keeps only the lines that apply at that moment and hides stations served only by unopened lines, so a new section can
ship days early and switch on by itself, offline too. For an extension, keep the old line (new id, `shut`) next to the
full line (usual id, `open`); a notice should list both ids. After the date, delete the shut line from `build_lines.py`.
Currently: Guangzhou GZ12W/GZ12E/GZ13S shut and GZ12/GZ13 open at 12:00 on 30 Dec 2026 — remove the three shut lines
in January. New-station positions come from OpenStreetMap via QLever (`coords_osm.json`), not guesses.

## Mistakes already made once

- **Wikidata labels** can be traditional Chinese (`simplified()` fixes it — but OpenCC turns 乾 into 干, so 乾 is kept),
  categories (`Category:…`), closed institutions, palace halls, ancient cities, Disneyland rides, or duplicates of a
  hand-written place under another name. The data check catches these; `wd_places.py` filters them.
- **"Dissolved"/"settlement" in Wikidata** are unreliable on their own (Old Summer Palace, Olympic Green).
- **A station can exist but be unroutable** (Zhangjiajie): check `audit.py` and `citytrips.js` for new cities, not just
  that the station appears in search.
- **Update button:** the app's "Check for updates" (Help → Offline, install & updates) compares the version on screen,
  not the cached one; the service worker version is a hash of the app files, so any app change makes a new version
  (and needs a new name in `source/news.json`).
- **Station positions** marked `est` are guesses; `build_region.py` prints them. Exits and places skip them.
- Big Wikidata queries time out: `wd_places.ask()` splits the area into quarters. A city whose download fails keeps its
  previous places (`compute()` falls back to `places_auto.json`).
- **Friends use iPhones; Playwright here is only Chromium.** `source/tools/webkit.js` runs the main paths in WebKit (part of `ship.sh`, 8 s). Add a line
  there for anything new that is sticky, folding, full-screen, or a new CSS feature. It is not a phone: notch, rubber band and address bar stay unchecked, say so.
- **A short class name in new CSS (`.tx`) turned every travel instruction bold.** Scope new rules (`#themes .done`), and read the "looks different from the live
  version" list `ship.sh` prints (`samelook.js`): everything on it must be wanted.
- Measure from `barEnd()` (the folded bar), not from the header: with a folding picture the header is taller at the top of the page.
- A drawing can be in the page and still not show (a box of zero width). Test pictures by their pixels (`themes.js t3`), and text over pictures
  by the contrast measured in a screenshot at several scroll points (`themes.js t6`).
- **A word can break inside a button without the button overflowing** ("Updat/e" was live for weeks). `fit` in `news.js` looks at every word, at 320 px and Large.
- Two drawings with the same SVG ids: in Chromium the first in the page wins, and if that one is hidden the second loses parts. `#npage` stands before `#themes`.
- A test must hold for the *next* release too: use a list or a date of its own, not what is newest today (`test_news.py` would have blocked Beta 1.0.1).
- A test that times out only in the full run is usually too many pages starting at once: measure (`one alone` against `twenty at once`), then let
  at most four start together (`turn` in `sign.js`) or wait for the thing itself. Don't rerun and hope; don't take screenshots during a release.
- `p.click()` in Playwright can scroll the page to the top by itself before it clicks. To test that the page stays put, tap: `p.touchscreen.tap(x,y)`.
- `#route` is the Route page AND the trip drawn on the map: in a test write `#map #route`.
- `elementFromPoint` skips what is `inert`, but people still see it: a map drawn under the form passed as "on top". Take `inert` off first, and look at the picture.
- A `position:sticky` box traps the `z-index` of what is inside it. The full-screen map needs its column `static`.
- The app can't know whether a mail was sent: never delete the person's words because a button was tapped.
- Test at the owner's phone size too (412 x 891): the settings sheet is shorter than the screen there, and only there it moved.
- A message (`.toast`) must lie above the full-screen pages: "Copied" was invisible in the guide for weeks (z-index 99 under 100).
- A timer that outlives a page writes into nothing: check `isConnected` (closing the guide within 0.2 s crashed it).
- "It failed before the change" counts only if the server was up: read the message of a failing test, not just the word FAIL.

- Between two trains the wait is the same inside the station and by way of the city (`waitOf`); only the first booked train gets the short one (`seatWait`). With different waits the planner sent people out of the station and back in.
- "Fastest" is strict (the owner, 25 December 2026): the shortest time shown comes first, also by a train that goes only a few times a day; of two with the same time the one with fewer changes. The simplest way is always one of "Other ways to go".
- `source/tools/plan.js` tests the planner and what is around it (night trains, rows that read the same, removed cities, search for famous cities). `long.js` fails when 10 trains a day go somewhere directly and the app has no direct way.
- A station that lost its trains goes out of the list in `rail_cn.py`; the build stops when a railway station has no train.

## For the January 2027 update (agreed with the owner on 25 December 2026; delete this part once it is live)

- What opened or closed around New Year: the `again` dates in `source/line_status.json` and the report of the check on 1 January. Look each one up first. Positions already collected: `references/openings-2027-01.md`.
- Lines expected at the end of December that were not open on the 26th: 衡港, 银巴, 杭州 – 德清 (Line 10), Guangzhou 12 and 13, Jinan 6 west.
- 济滨 and 南珠 (玉林北 – 岑溪东) opened on 26 December but are not in the train download: no timetable was out yet. Look again.
  The whole 渝昆 line is expected in June 2027.
