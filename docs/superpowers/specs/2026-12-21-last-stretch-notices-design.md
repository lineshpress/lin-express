# Last stretch hand-off and service notices — design

Date: 2026-12-21. Approved by the owner in conversation ("That sounds good", with "Where I'm staying" instead of "my hotel").

## Why

Lin Express gets a traveller to the right station exit, offline. Two gaps remain:

1. **The last stretch.** From the exit to the hotel, flat or sight, and sometimes a taxi instead. Map and ride apps do
   that well online; Lin Express should hand over in one tap with the right destination, not try to do it itself.
2. **Things that changed.** Closed stations, newly opened ones, holiday timetables. A route that ignores them sends
   someone to a shut entrance. A small, curated list the app checks when online is reliable and cheap.

Both stay true to the owner's standing decision: the app works offline, and anything online degrades gracefully and is
never needed to plan a trip.

## Goals

- At the end of every route: walk to the destination in **Amap 高德** or **Apple Maps** with one tap; a box for any other
  destination; a ride with a ready-to-copy Chinese pickup line and a button to open DiDi.
- A saved **"Where I'm staying"** — any kind of accommodation (hotel, hostel, flat, a friend's place, a campsite),
  typed or pasted once, offered at every trip ending.
- **Service notices**: a curated `notices.json` on the website. The app fetches it when online, keeps the last copy for
  offline use, shows a banner on routes it affects and a full list in Help.
- The monthly update check **drafts** suggested notices (with sources) in its report; nothing goes live without the owner.

## Non-goals

- No live data, no train-position tracking, no scraping of metro websites from the phone.
- No booking or paying for rides inside Lin Express; no accounts.
- No maps or walking directions inside Lin Express.

## Anti-goals (a failure even if it works)

- A notice that isn't true. Every notice has a source; nothing is invented to fill the list. An empty list is fine.
- Anything that blocks or slows trip planning when offline, or that errors when the notices file can't be reached.
- Sending someone to the wrong place: an approximate coordinate dropped on a Chinese map (WGS-84 vs GCJ-02 offset,
  ~300 m) presented as exact.

## Approaches considered

- **Walking hand-off by coordinates** (Amap `navigation` with `to=lon,lat`): direct walking route, but Lin Express
  has no coordinates for hotels, and station/place positions are WGS-84 while Chinese maps use GCJ-02. Rejected.
- **By name** (chosen): Amap `search` with keyword + city, Apple Maps `daddr=<name>&dirflg=w` (walking directions from
  where the phone is — the exit). Names are what travellers have (booking confirmations give the Chinese name/address).
  Amap needs one extra tap (pick the result, then 路线 → walking); Apple Maps goes straight to walking directions.
- **Ride: DiDi deep link with pickup** — not publicly documented; can't be built reliably. **Chosen instead:** a copyable
  Chinese pickup line (DiDi and drivers recognise metro exits as pickup points) plus a button that just opens DiDi.
- **Notices live** (fetch metro operators' sites) — fragile, blocked hosts, needs scraping per city. **Chosen:** a
  curated file, checked by a validator, refreshed via the monthly report and the owner's yes.

## What the traveller sees

### At "You have arrived" (step-by-step view, route list, and the arrive line of the share text stays as is)

```
Last stretch 最后一段
Walk to Big Wild Goose Pagoda 大雁塔        [Amap 高德] [Apple Maps]
Walk to where I'm staying: 汉庭酒店(大雁塔店) [Amap 高德] [Apple Maps]
Somewhere else: [______________]            [Amap 高德] [Apple Maps]
Get a ride 打车: 地铁大雁塔站B口  [Copy]      [Open DiDi 滴滴]
Needs mobile data. Your trip plan works without it.
```

- "Walk to <place>" only when the trip was planned to a known place (`selPlace.to`).
- "Where I'm staying" row only when one is saved; otherwise a small "Save where you're staying" link (opens the editor).
- The pickup line uses the exit the app recommends (the place's exit, else none): `地铁{站}站{X}口`, or `地铁{站}站` with
  no exit; for railway stations (name already ends in 站) the station name alone. In Hong Kong and Macau the same line
  in Chinese is still useful to a driver.
- "Open DiDi" opens the DiDi app (URL scheme). If it isn't installed or the scheme does nothing, the line under it says:
  "If DiDi doesn't open, open it yourself and paste the pickup." The owner tests this on their iPhone (DiDi's scheme is
  not publicly documented).

### "Where I'm staying"

- One saved entry on the phone (localStorage), any accommodation, free text: a name or a pasted Chinese address.
  Optional: nothing else is needed to use the app.
- Edited in Help (new tile **"Where I'm staying"**, with a one-line explanation and Save/Clear) and from the arrival
  card's "Save where you're staying" link.
- Sent to the map apps as typed. Never sent anywhere else.

### Service notices

- **File:** `notices.json` at the site root:
  `{"updated": "YYYY-MM-DD", "notices": [{"id", "from", "to", "city", "lines": [], "stations": [], "kind", "en", "zh", "src"}]}`
  - `kind`: `closure` | `opening` | `hours` | `other`; `from`/`to` inclusive dates (`to` may be empty for open-ended
    openings, which then show for 30 days); `city` a city code; `lines`/`stations` the app's own ids (empty = city-wide).
  - `src`: the URL the notice comes from (required).
- **Validator** `source/tools/notices.py`: ids exist in the data, dates parse and `to >= from`, both languages present,
  `src` is an https URL, no duplicate ids. Run by the ship script and a test; a bad file can't ship.
- **App:** on start and when coming back online (the existing update "poke"), fetch `notices.json` (network only, never
  cached by the service worker) and keep the last good copy in localStorage with the time it was fetched. Offline, use
  the copy. If the fetch fails, nothing visible changes.
- **On a route:** a banner at the top of the result (and on the first step of the step-by-step view) for each notice
  active today that touches the route: a leg on one of its lines, one of its stations on the route (boarding, alighting,
  changing or passing through), or — city-wide notices — any part of the route in that city.
  `⚠️ Line 2: 天府广场 closed 10–15 Jan. 天府广场站封闭. (source)`
- **Help → "Service notices"** tile: current and upcoming (next 30 days) notices grouped by city, "Last checked <date>",
  or "No notices right now" / "Not checked yet — connect to the internet".
- **Single-file artifact:** fetches the same file by absolute URL (GitHub Pages allows it); if the artifact's sandbox
  blocks it, the feature simply shows nothing.

### Monthly check

- The scheduled task also searches the web for closures, openings and holiday timetables in the app's cities for the
  next ~6 weeks (Spring Festival, National Day…) and lists **suggested notices with sources** in its report, plus new
  stations its OpenStreetMap comparison found. Report only, as now.
- When the owner says yes, the notices are added to `notices.json` and shipped (ship skill). Expired notices are
  removed at the same time.

## Constraints

- Offline-first: nothing here may delay first render or trip planning; network work happens after the page is up.
- iPhone Safari / installed PWA. Links open the native apps (`callnative=1` for Amap; `maps.apple.com` opens Apple
  Maps on iPhone).
- No new hosts for the app itself besides the existing site; map/ride apps are opened, not called.
- Every visible string has English and Chinese where a local might read it (pickup line, notices).

## Starting content

Research real, sourced notices for the app's cities for the coming weeks (e.g. New Year's Eve extended service,
Spring Festival 2027 timetables, closures, openings). Add only what has a source. If nothing verifiable is found, ship
an empty list.

## Settled after the builder check (designer's calls)

- **Which date:** the app has no travel date, so notices are matched against the phone's date: a notice shows on a
  route when it is active today **or starts within the next 7 days**; one not yet active says "from 10 Jan". Expired
  notices never show — the date filter runs on the phone, so a months-old saved copy can't show a stale closure.
  Help lists current and next-30-days notices, with "Last checked <date>".
- **Touches the route:** a leg on one of the notice's lines (any kind: metro, tram, rail, ferry, bus); a station of the
  notice anywhere on the route — boarding, alighting, a change or walk between stations, or **any stop the train
  passes** on a ridden segment; city-wide notices (no lines, no stations) when any station of the route is in that city,
  including one leg of a cross-city trip.
- **Where banners appear:** all matching notices at the top of the route result and on the first step of the
  step-by-step view; a notice that names a station or line is repeated on the step where that station or line comes up.
- **Endings that aren't metro stations:** the pickup line is `地铁{站}站{X}口` only for metro/light-rail stations;
  railway stations, tram stops, ferry piers and bus terminals use their Chinese name alone (广州南站, 港澳码头). The
  card shows everywhere, Hong Kong and Macau included (Amap covers both; city passed as its Chinese name).
- **Deployment:** `notices.json` lives at the repository root, served at
  `https://lineshpress.github.io/lin-express/notices.json`. The installed app fetches it relative to itself; the
  single-file artifact uses that absolute URL. The validator runs in the ship skill's script
  (`.claude/skills/lin-express-ship/scripts/ship.sh`) and in the Python tests. No size cap needed (a few KB).

## Left to the builder

- Exact styling of the card and banner (follow the current looks; banner reuses the gap-note style).
- Wording of short explanations, within the plain-English rule.
- How the validator and notices tests are split across files.
- Whether "Somewhere else" remembers the last value (session only is fine).

## Calls made in this design (owner to check)

- Destinations go to map apps **by name**, not coordinates (offset risk); Amap needs one extra tap.
- DiDi gets a copyable pickup line plus an "open the app" button, because no public deep link with a pickup exists.
- Notices are curated with a required source, validated before shipping, and drafted by the monthly check — never
  published automatically.
- City-wide notices (holiday hours) show on any route in that city.
