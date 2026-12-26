---
name: lin-express-japan
description: Use when the work is about a Japan version or sister app of Lin Express - Tokyo or other Japanese trains, the Tokyo sample page, a "data saver" planner instead of Google Maps, live times or service alerts in Japan, Japanese railway data and licences (ODPT, Toei, ekidata), or linking the China and Japan apps into one ecosystem. Also at the start of any session on the branch `japan`.
---

# Lin Express Japan

A sister app for Japan, not part of the China app: calm, offline, step by step, for the owner, family and friends. It should be usable **in place of Google Maps with
very little data**. State on 26 December 2026: ideas and research done, the Tokyo sample is built (`docs/japan/tokyo-sample.html`, also a private artifact), **no app**, no repository of its own.

| Read | For |
|---|---|
| `references/sample-tokyo.md` | the sample: one Tokyo trip as a tappable page, every fact checked |
| `references/ideas.md` | how the data saver could work, the ecosystem, what is still open with the owner |
| `references/research.md` | which data may be used, live sources, measured data use, competitors, links |
| `scripts/toei.py` | Toei's open data: which trains stop where, station codes, alerts now |
| `scripts/look.js` | the China app's real trip screen and guide as HTML and pictures, to borrow the look |

From `lin-express-handbook` read "How the owner likes to work", "The look" and "Mistakes already made once". Its data, release and update parts are about China only.

## What the owner has decided

- **ON HOLD (the owner, 26 December 2026): the Japan idea is dropped for now.** Build and propose nothing until they bring it up themselves. If they do, start with "Plan online, save the guide offline" in
  `references/research.md`, and check first whether the Japanese times may be stored.
- **A sister app**, so that China stays safe. Not a section inside the China app.
- **Sample first.** They said yes to "a private sample page, not an app: one Tokyo trip showing the guide, the 'take this train, not that one' step, the live button and an
  alert". That yes covers the sample only. Building the app needs a new yes.
- **"I want this to be something that can be used in place of Google Maps. A 'data' saver planner, if you will"**; live features may use a little data. (Earlier advice from Claude was "don't try to
  replace Google Maps"; the owner's wish came after it and counts.)
- Later, 26 December 2026: "data saver" was **a figure of speech**. The real question is whether the app is **genuinely worth making**, as something they would use in place of Google Maps. Claude's
  answer: not as a full replacement; perhaps as a small set of trip guides beside Google Maps. **The owner agreed: no full Japan app** (Google Maps and others do it all already; the appeal was
  the idea of several apps). They asked what a trip guide would look like; building any needs a new yes.
- **An ecosystem between the Lin Express apps** is their idea, but they are not sure what it would look like. Don't ask again what they had in mind; show examples.
- For: the owner, family and friends finding their own way too, some with little English, Android and iPhone.
- Not known: which Japanese cities, and when. It has been asked twice. Don't ask again; let it come.

These carry over from the China app: plain English; samples before new looks; offline comes first; no feature bloat; station names in English and in the local script;
every line and station needs proof that it runs; a service notice needs a real source and the owner's approval; Khmer stays off until a relative has checked it; say "created" or
"updated" an artifact, never "published"; never create a pull request, and only the owner creates a repository.

## Four traps when the China code is reused

All `lineshpress.github.io` pages are one site to a browser. Checked in the live app on 26 December 2026:

| Copied as it is | What happens | In the Japan app |
|---|---|---|
| `"id": "./"` in `manifest.webmanifest` | resolves to `https://lineshpress.github.io/`, the China app's identity: a phone can take both for one app | its own id, such as `/lin-express-japan/`. Leave China's alone: a new id there breaks installed copies |
| cache names starting `lin-express-` in `sw.js` | each app deletes the other's offline files at its next update | another start, such as `linjp-`; `lin-express-japan-` is **not** safe |
| `localStorage` keys `lin-*` | shared: one app changes the other's recent trips, city and settings | own keys (`linjp-*`); share on purpose only what should be shared, such as text size and theme |
| IndexedDB `lin-packs` | shared, downloads mix | own database name |

On iPhone, installed web apps keep separate storage, so nothing can be shared that way there (known behaviour, not tested by us).

## Rules for data

- The files are public, so **only data that may be passed on goes into a repository or a page**: Toei (CC BY 4.0, with credit) and ekidata.jp. Tokyo Metro, Yokohama, Kyoto subway, TX and others may be shown but not handed out in reusable form; JR East, Keikyu, Keio and others come from a contest licence that ends on 12 March 2027.
- Timetable sites (Keikyu's search, NAVITIME, Google) are for checking a fact, never for copying.
- "Does this train stop here?" must come from a timetable or the operator's stop table, not from a type's name: at Sengakuji the same "Limited Express" can be a local train further on.

## Where things go

- China app and its fixes: its own chat and branches. If the Japan work finds a bug in shared code, tell the owner; don't fix it here.
- This branch: hand-off, research, samples. The app itself gets its own repository once the owner says build; then move this skill there.
- Update these files when a decision falls or a fact changes, and commit to `japan`.
