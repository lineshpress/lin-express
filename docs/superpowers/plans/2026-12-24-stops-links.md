# Beta 1.1: trips with several stops, the way back, trip links, emergency numbers

**Goal:** plan a day with several places without the Route tab growing with every stop; turn a trip round in one tap; send a trip as a link; show the emergency numbers.
**Design:** chosen by the owner from working samples (claude.ai artifacts "Stop layout mix", "Way back samples", "Stops and trip link samples"). The pictures there are the reference; this page says how it works and what was decided on the way.
**Built by hand, test first** (`source/tools/stops.js`), one independent review, one fix pass, then ship.

## How it works
- A trip is a list of 2 to 8 places: From, stops, To. Fields: `FS` (ids from, v1.., to), read and written only with `pts()` / `setPts()`. `sel.from` and `sel.to` stay the two ends.
- More than two places make a **plan**: one trip per piece. The app shows **one trip at a time**, drawn by the same code as a simple trip. Everything that draws a trip reads `tv` (the trip in view: ends, places, clock), never `sel`.
- The search box folds: a numbered line (dot = start, 1, 2, 3...; tap a number to open that trip), "All", the destination, a pen (the list) and a plus (add a stop). Recents and Fastest / Leave now stay where they were.
- "All" is a departure board with every trip. The pen opens the list: drag, x, "Add a stop", reverse, Done.
- The map shows every place with the same number, the trip in view bright, the others faded. A tap on a number opens that trip. It stays still between trips, but moves closer when the trip in view would be under 40 px.
- At the end of a trip: "Then to X", "Next trip", "How long here?". After the last: "Where next?" with "Choose a place" and the way back.
- **The way back never adds a place.** Simple trip: "Back to X" turns it round. Plan: "Go back" asks: straight to the start (a new simple trip, the plan stays under Recent) or the same stops in reverse. The start and end of the whole plan come from `pts()`: inside a trip of the plan `tv` holds only that piece (the bug of the first sample).
- **Links:** `https://lineshpress.github.io/lin-express/#GZ.Tiyu-Xilu_GZ.Canton-Tower`. First part = the id's prefix (city, or R for railway stations), then the English name in letters, digits and hyphens. Where two stations share it (four pairs today) a line is added: `GZ.Xiaogang.GZ8`. Share sends names, time, link and the written steps, so it is useful where the site can't be opened.
- Opening a link: the trip opens, a card says a friend shared it; without a set-up yet the trip comes first and the card has "Set up the app"; with a city missing the download page names the trip and opens it afterwards.
- **Emergency:** a small card above the topics of Help: 110, 120, 119; Hong Kong and Macau 999.

## Decisions (what it costs if wrong)
1. The plan, the trip in view, finished trips and "how long here" are kept over a restart (Android closes apps in the background). Cost: little; "Straight to" or x ends a plan.
2. Times: a later trip has a clock time only when every stay before it is known. Without it: leaving now → "Leave now, arrive 10:25"; "Leave at" → "Arrive 9:45 or later"; "Arrive by" counts back from the end → "Leave by 17:05 or earlier". Finished trips no longer count. Cost: one wording to change.
3. While the list is open, the entry under Recent is replaced, not added to: reordering must not fill the four places. A longer version of a trip replaces the shorter one.
4. Changing the list keeps the finished trips and the trip in view as far as the first places are the same.
5. Links carry stations, not the place, the time or "Fewer changes". Cost: a friend sees the station instead of "Canton Tower (sight)".
6. Easy view: the block with what comes next shows on the last card only.
7. Links skip the start-up animation: a friend wants the trip.
8. Back on Android closes the "Go back" popup and the open list; it does not walk back through trips.
9. (After the review.) "Next trip" and the board only look at a trip. A trip counts as finished when the guide's Finish is pressed, or with the small "Leave now" on a later trip; finishing one finishes those before it. Cost: somebody who never presses either keeps times counted from the start.

## Tasks
1. `stops.js` parts: choose (c), line and trips (l), board (b), map (m), list (e), times (t), recents and restart (r), way back (w), links (k), help (h), looks: Easy view, large text, 340 px, side by side, map settings (v), Back (a). Each written before its code and seen failing.
2. `template.html`: `tv`; fields; plan; folded box; board; list; map; next and way back.
3. Links and share. 4. Help card. 5. Chinese, `news.json` 1.1 with pictures, handbook, README, suites list, WebKit.
6. All suites, pictures looked at in light and dark, review, fixes, ship, artifact.

## Review focus
- A plan with the same station twice (A, B, A), or twice in a row; a piece with no route; a piece that needs a download.
- A field left empty: tap away, Escape, Back, "Nearest station" that fails, a download started from a stop.
- A link that is cut off, has a station that doesn't exist, or 20 places; a link while a plan, the guide or the set-up is open.
- Plans across midnight; "Arrive by" with stays longer than the time there is.
- The old version reading what the new one saved, and the other way round.
