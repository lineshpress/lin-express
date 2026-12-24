# Station sign look — design

Date: 2026-12-24. The owner built this up through an "eye test" of 14 choices and four rounds of samples, then approved
the sample and said yes to it replacing the four old looks.

- Approved sample, to try: https://claude.ai/artifact/37KyiEm3Nh4kWp21kVwgrd (version `1798085029-cf2d`)
- Its source, for exact sizes and colours: `2026-12-24-station-sign-sample.src.html` in this folder (data left out).
- **The sample wins on looks; the app wins on features.** Where they differ, keep the app's feature in the sample's style.

## Why
The owner found the current app and the first samples "too plain", "too busy" and "like every other app". They want the
directions to feel like the black boards in the stations, while keeping what already works: the coloured line joining
the steps, a map you can move, recents in view, and search as a small popup.

## What the traveller sees
1. **Top:** black strip with the logo, the name, 中国地铁与火车, and a gear.
2. **Bottom bar:** floating, five named tabs, the open one softly tinted red. It stays on every screen and slides its tint.
3. **Form:** black board with From, To and swap; under them a sideways row of recent trips; then Fastest and Leave now.
   It stays open after a trip is chosen.
4. **Tapping × or a name:** that field alone becomes a search box and a small popup drops under the recents, over the
   trip. Closing it without choosing puts the old station back.
5. **Trip answer:** very large time, arrival time, changes, stops and fare; a line diagram of the whole trip; Start guide
   (red), Show to staff, Share.
6. **Directions:** one separate card per ride: black board with the line badge and "Board the train toward 往", the
   line's colour underneath, plain text below. The coloured line joins the cards but never crosses one.
7. **Arrival:** yellow 出 board, yellow exit plates, lift hint, last stretch.
8. **Map:** drag, pinch, double-tap, tap a station for Start here / Go here, plus full screen.
9. **Other tabs, first-run setup, guide and staff card** take the same boards, plates and drawn icons.

## Settings (the gear)
| Setting | Choices (first is the default) | Saved as |
|---|---|---|
| Text size | Small, Medium, Large | `lin-text` = s, m, l |
| Corners | Square, Slight, Round | `lin-corners` = crisp, soft, round |
| Map | Behind the trip, Near the top, At the end | `lin-map` = behind, top, end |
| Connecting line | Beside the boards, Between the boards | `lin-line` = side, gap |
| Light or dark | Auto, Light, Dark | `lin-theme` (as today) |
| Easy view | Off, On | `lin-easy` (as today) |

## Things the sample did not show, and what we do
These are my calls; the owner sees them with the plan.
- **Saved places** move from their own row under the form into the popup, above Nearest station, with "Save a place" and
  "Edit saved places" there. The bug where tapping one could open a different one is fixed on the way.
- **Easy view** keeps its one-card-at-a-time steps. Its button moves from the header into the gear. While it is on, text
  is always Large.
- **The step-by-step guide** keeps everything it does today (counting stops, "get off at the next stop", read aloud,
  show to staff). It gets the big black board and a tab for each ride.
- **Service notices and "Check the time" warnings** stay in full view, never folded away.
- **Buses, taxis, ferries, border crossings, station changes and walks** sit on the dashed part of the line between cards.
- **"Other ways to go"** stays under the directions.
- **Big screens** (over 900 px) keep two columns with the map always on the right; the Map setting is hidden there.
- **City buttons on the map** (Guangzhou, Foshan … All) appear in full screen and on big screens, not in the small strip.
- **Help → Appearance** opens the same settings, and keeps the start-up animation and "show the setup again".

## Ready for themes
Themes are the next piece of work and are **not** in this one. To make them cheap, every colour in the app is a named
token in one block. A theme will then be a second block of the same names. Line colours are never themed: they must match
the real signs.

## Not in this work
No change to routes, data, packs, downloads, offline behaviour or notices. No new online hosts. No themes yet.
**This would be a failure if** a feature of today's app went missing, saved places or recents were lost on update, or
opening the app got slower.

## Approaches considered
- **One new look, old four removed (chosen by the owner):** simplest app, each future change is made and tested once.
- A fifth look beside the four: nobody loses a look, but the new layout would have to work five ways.
- A separate new app page: safest for the old app, but two apps to keep up to date.
