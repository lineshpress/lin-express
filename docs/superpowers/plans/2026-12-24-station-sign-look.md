# Station Sign Look Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Give the real app the approved station-sign design, with six settings, in place of the four old looks.

**Architecture:** Same single page (`source/template.html`) and the same trip, search, map and pack code. `looks.css` is rewritten as one look on named colour tokens. Settings live on `<html>` as `data-text`, `data-corners`, `data-map`, `data-line`, set before first paint. The one existing `#mapwrap` is moved between places in the page rather than drawn twice.

**Tech Stack:** Vanilla HTML/CSS/JS, Figtree, Python build, Playwright suites.

**Spec:** `docs/superpowers/specs/2026-12-24-station-sign-look-design.md`; exact sizes and colours in `docs/superpowers/specs/2026-12-24-station-sign-sample.src.html`.

## Global Constraints
- The sample wins on looks; the app wins on features. Nothing the app does today may disappear.
- Keep these ids and classes, which the 13 suites use: `#from #to #swap #near #res #favs #fadd #recent #easybtn #mapwrap #map #t-route #t-lines #t-maps #t-help #t-rail #ovl .sug .exits .stretch .ecard .notice .hback [data-guide] [data-share] [data-h]`.
- Keep the saved keys `gzsz-metro`, `lin-favs`, `lin-stay`, `lin-theme`, `lin-easy`, `lin-intro`, `lin-setup`. New: `lin-text` s|m|l, `lin-corners` crisp|soft|round, `lin-map` behind|top|end, `lin-line` side|gap; the first is the default, and any other value falls back to it. `lin-look` is removed on start.
- Every colour outside `source/data*` and line colours is a token declared in one light block and one dark block. No raw colour elsewhere in `looks.css`.
- Text at least 14px at Small; tap targets at least 44px; text contrast at least 4.5:1, light and dark.
- Text size uses CSS `zoom` on text areas only, never on `#mapwrap`, `#ov` or the bottom bar.
- Fixed things at the bottom (`.toast`, `.updbar`, `#dlbar`) sit above the floating bar. Respect the iPhone safe area.
- Honour reduced motion. Offline as before; no new hosts. No personal details in any file.

## Review Focus
1. **An update on a phone with saved places, recents and an old look:** all kept, new look shown, no flash of the old one. Test: Task 1.
2. **Long or awkward trips** (border, ferry, taxi, station change, loop line, a trip that begins at a railway station, 5+ rides, longest station names at Large on a 360px phone): no sideways scroll, no cut text, the line never crosses a card. Test: Task 5.
3. **Closing the search without choosing, or typing nonsense then closing:** the old station and trip come back. Test: Task 3.
4. **Dragging the small map strip versus scrolling the page:** the map moves only inside the strip, the page scrolls everywhere else, and tapping a station still opens Start here / Go here. Test: Task 6.
5. **No trip to draw** (same station twice, no route, city not downloaded): message and download button show in every Map setting, with no empty gap. Test: Task 6.

---

### Task 1: One look, colour tokens and settings storage
**Files:** Rewrite `source/looks.css`; Modify `source/template.html` (head script, `:root` colours, `LOOKS` block), `source/tools/build.py`; Delete `source/tools/looks.py`, `source/fonts/Archivo.woff2`, `source/fonts/InterTight.woff2`; Create `source/tools/sign.js`; Modify `.claude/skills/lin-express-ship/scripts/ship.sh`.
**Produces:** `SETS` = `{text:['s','m','l'],corners:['crisp','soft','round'],map:['behind','top','end'],line:['side','gap']}`; `getSet(k) -> string`; `setSet(k, v) -> void` (saves, sets `document.documentElement.dataset[k]`, fires `lin-set` on `document` with `detail:{k,v}`); both on `LX`. CSS tokens: `--page --card --ink --mute --line --soft --link --acc --acci --tint --tinti --sign --sign2 --sline --signi --signm --plate --platei --halo --mapbg --R --r --P`. `ic(name, size=24) -> string` (inline drawn icon).
- [ ] Tests in `sign.js`: with `lin-look=calm`, two favourites and three recents stored, load → favourites and recents intact, `lin-look` gone, `data-text=s data-corners=crisp data-map=behind data-line=side`; `lin-text=zzz` → `s`; `setSet('corners','round')` survives a reload and is on `<html>` before the first paint; light and dark token pairs (ink/page, mute/card, tinti/tint, signm/sign, acci/acc) all reach 4.5:1; no raw `#hex` in `looks.css` outside the two token blocks.
- [ ] Run `node source/tools/sign.js /tmp/shots`, see it fail; implement; build; see `ERR []`.
- [ ] Add `sign` to the suite list in `ship.sh`. Commit.

### Task 2: Header, floating bar and settings sheet
**Files:** Modify `source/template.html` (header, nav, `#ovl` styles, `switchTab`), `source/looks.css`, `source/tools/sign.js`, and the suites that press `#easybtn` (`feat.js`, `notices.js`, `stretch.js`, `stepfree.js`).
**Consumes:** `SETS`, `getSet`, `setSet`, `ic`.
**Produces:** `openSettings()`, `closeSettings()`; `#gear`; `#sheet` (dialog) holding `[data-set][data-v]` buttons, the `[data-th]` buttons and `#easybtn`. `nav` keeps its `#t-*` buttons.
- [ ] Tests: all five tabs open from the bar, on every tab, with the bar in view at the end of the page; each tab returns to where it was scrolled; tapping the open tab goes to the top; the gear opens the sheet, focus moves in, Escape, Done and tapping outside all close it and return focus; every choice shows as pressed and applies at once; Easy view turns on from the sheet; `.toast`, `.updbar` and `#dlbar` do not overlap the bar at 390x740.
- [ ] Update the four suites to open `#gear` before `#easybtn`. Run them and `sign.js`: fail, implement, `ERR []`. Commit.

### Task 3: Form, search popup, recents and saved places
**Files:** Modify `source/template.html` (form HTML, `setupField`, `pick`, `showFavs`, `favMenu`, `favAdd`, `showRecent`, `setWhen`, `mb`), `source/looks.css`, `source/tools/sign.js`, `source/tools/feat.js`.
**Produces:** `openField(f)`; `closeField(restore=true)`; the popup keeps class `.sug` and is anchored under `#recent`. Saved places are found by their own object, never by position in a filtered list.
- [ ] Tests: tapping × on To leaves the trip in `#res`, focuses the box and opens the popup; Escape, tapping outside and typing "zzzz" then closing each bring back the same station and trip; choosing a result plans it; the empty popup lists saved places, then `#near`, then `#fadd`; typing gives today's results (stations, places, not-downloaded cities, gap notes, Amap/AI help); recents show with the popup shut and with it open, and one tap loads the trip; with favourites `[place in a removed city, Hotel, Work]`, tapping Hotel uses Hotel, and removing Work removes Work; Leave at / Arrive by still show the time box and change the times; the choice of Fewer changes is still remembered.
- [ ] Fail, implement, pass `sign feat mob exits opening packs`. Commit.

### Task 4: Trip answer and line diagram
**Files:** Modify `source/template.html` (`render`, `timesHTML`, `toolsHTML`, `altsHTML`, `ribHTML`), `source/looks.css`, `source/tools/sign.js`.
**Produces:** `answerHTML(tr) -> string` (time, arrival, changes, stops, fare); `stripHTML(tr) -> string`, replacing `ribHTML`, with an `aria-label` that reads the trip out.
- [ ] Tests: 广州南站→广州塔 shows the time, "1 change", "10 stops" and a diagram with Lines 7 and 3; 体育西路→SZ:机场 shows hours and minutes and four rides; diagram badges and names stay inside the page at 360px, Small and Large, for 1 to 6 rides; the full fare text is under "Times and fares"; notices and "Check the time" are visible without opening anything; other ways to go still switch the trip.
- [ ] Fail, implement, pass `sign notices test3 feat`. Commit.

### Task 5: Station boards and the connecting line
**Files:** Modify `source/template.html` (`rideHTML`, `trainHTML`, `walkLi`, `stepLi`, `withNotes`, `exitsHTML` styles), `source/looks.css`, `source/tools/sign.js`.
**Consumes:** `data-line` from Task 1. **Produces:** `boardHTML(o) -> string` with `o = {badge, color, small, zh, en, icon}`, used again in Task 7; `lite(color) -> string`, which lightens dark line colours for the dark background only.
- [ ] Order inside a ride card: where to start or change, the train to take, stops and time, right-train check, line note, station tip, stops in between.
- [ ] Rule: the line lives outside cards. "Beside" is a left column with a ring at each board; "Between" is only in the gaps. A ride is solid in the line's colour; everything else is dashed grey. `change` text stays in the next card; `enter exit walk bus city taxi xfer border` text sits on the dashed part.
- [ ] Tests: for trips covering every step kind (`ride` on a normal and a loop line, `rail`, a ferry, `change`, `enter`, `exit`, `border`, `bus`, `city`, `taxi`, `xfer`, `walk`, `arrive`), today's instruction text for each is still present; in both line settings no line element overlaps a card's box, and the gaps between solid and dashed parts are 0 to 2px; no sideways scroll at 360 and 390px, Small and Large; one card per ride plus the arrival card; step notices appear in the right card; SZ Line 11 is visible against the dark page (3:1 or better).
- [ ] Fail, implement, pass `sign exits stretch stepfree notices opening`. Commit.

### Task 6: The map in three places, and full screen
**Files:** Modify `source/template.html` (`setVB`, `highlight`, `setArea`, `openStationAction`, `openPop`, map markup), `source/looks.css`, `source/tools/sign.js`, `source/tools/mob.js`.
**Produces:** `placeMap()` (moves `#mapwrap` into the slot for `data-map`, or the right column over 900px); `mapPad = {top, bottom}` used by `setVB` when fitting; `fullMap(on)`; `#mapfull` button.
- [ ] Tests with real touch events: in each setting, drag and pinch move the map and leave the page where it is, while dragging the trip scrolls the page; the whole trip fits in the visible strip after choosing it; tapping a station opens Start here / Go here and works, in the strip and full screen; full screen has close, zoom in, zoom out, whole trip and the city buttons, and gives the map back afterwards; Lines → tap a stop → its map popup still opens; no route, same station and a city not downloaded show their message with no empty strip; at 1200px wide there are two columns and no Map setting; changing Map in the sheet moves it at once.
- [ ] Measure: opening the app and choosing a trip take no more than 10% longer than on the live version (same machine, median of 5).
- [ ] Fail, implement, pass `sign mob maps test3`. Commit.

### Task 7: Guide, Easy view and staff card
**Files:** Modify `source/template.html` (`drawGuide`, `cardHTML`, `signHTML`, `trainSign`, `easyHTML`, `staffCard`), `source/looks.css`, `source/tools/sign.js`.
**Consumes:** `boardHTML`, `ic`.
- [ ] Tests: the guide has one tab per ride plus Exit, and a tab jumps to that ride; counting stops still reaches "Get off at the NEXT stop" and "Get off now! 下车"; Back, Next, Read aloud and Show to staff still work; Easy view shows one card at a time at Large whatever Text size says, and restores it when turned off; the staff card fills the screen and its Chinese text is unchanged.
- [ ] Fail, implement, pass `sign feat notices stretch stepfree`. Commit.

### Task 8: Lines, Maps, Help, Trains and first-run setup
**Files:** Modify `source/template.html` (those sections, `renderLines`, `renderRail`, Help tiles, `#h-look`, `openSetup`), `source/looks.css`, `source/tools/sign.js`.
- [ ] Every Help section, download list, notice and credit keeps its words, except where they name something that moved: "the buttons at the top" becomes "the gear at the top".
- [ ] Setup's "Look" step becomes Text size and Corners. Help → Appearance shows a button that opens the settings sheet, then the start-up animation and "show the setup again".
- [ ] Tests: every `[data-h]` tile opens its section and comes back; setup finishes and its choices stick; the Trains tab still opens a planned trip; line cards list every stop; no tab scrolls sideways at 360px, Large; no emoji left in the tabs, tiles or boards.
- [ ] Fail, implement, pass `sign dlui packs updbtn maps exits`. Commit.

### Task 9: Docs, review and ship
**Files:** Modify `.claude/skills/lin-express-handbook/SKILL.md`, `.claude/skills/lin-express-ship/SKILL.md`, `source/README.md`.
- [ ] Handbook: one look; the settings and their keys; the token rule; "the line never crosses a card". README: fonts and `looks.css`. Ship skill: 14 suites.
- [ ] Screenshots of every tab, light and dark, Small and Large, at 390px, looked at by eye against the sample.
- [ ] One independent review of the whole branch, one fix pass, then `ship.sh --push` and update the app's artifact.
- [ ] Final message: what changed, my rulings with their cost if wrong, deferred minors, and a short iPhone checklist (drag, pinch, the bar with the keyboard open, home-screen version, update keeps saved places).
