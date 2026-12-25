---
name: lin-express-data-check
description: Traveller's-eye quality check of Lin Express place and station-exit data — duplicates of hand-written places, traditional characters, closed hospitals, wiki junk names, palace halls listed as places, bad walking distances, odd exit letters. Use it after ANY change to places, exits or city data (wd_places.py, osm_exits.py, places.py, build_region.py, a new city or pack), before shipping, during the monthly update check, and whenever the owner reports a wrong or odd search result, even if they don't ask for a "check".
---

# Lin Express data check

People type a place name on their phone, in a city they don't know, and follow what the app says. A wrong entry is worse
than a missing one: a duplicate can hide a hand-written tip, a closed hospital sends someone to a building that isn't one,
a traditional-character name doesn't match the simplified text they type. This check looks at the data the way that
person meets it.

## Run it

```bash
python3 .claude/skills/lin-express-data-check/scripts/check_data.py            # the built data the app ships
python3 .claude/skills/lin-express-data-check/scripts/check_data.py --fresh    # what the cached downloads would give
python3 .claude/skills/lin-express-data-check/scripts/check_data.py --city XA --all
```

- Use the plain run after `build_region.py`, and before shipping (the ship skill runs it for you).
- Use `--fresh` after `wd_places.py --fetch-only` / `osm_exits.py --fetch-only` (the monthly check), to judge a refresh
  before applying it. It writes nothing.
- It exits 1 on a blocking problem. It takes about a second.

This check is about names, positions and exits. Whether a line or station is **open** is another one: `python3 source/tools/line_status.py` (handbook, "Is it running?"). Run both after any change to stations or lines.

## What it reports and what to do

**Blocking (fix, then rebuild):**

| Problem | Usual fix |
|---|---|
| Station in the wrong place, on another one's spot, or with a neighbour's English name | `station_pos.py` (needs the caches of the monthly check); a wrong name: `fix` or `EN` in `pack_meta.py` |
| Hand-written place and a Wikidata copy, or the same place at two stations | Teach `same_place` in `source/tools/wd_places.py` the naming difference (with a test in `test_exits_places.py`); if it's a one-off, Wikidata data is wrong — leave the hand-written one |
| Traditional characters outside Hong Kong/Macau | `simplified()` in `wd_places.py` (keeps 乾: OpenCC turns 乾清宫 into 干清宫 — check any new exception the same way) |
| `Category:` label, Q-id, missing English | filter in `wd_places.pick_places` / `not_a_place` |
| Former / closed hospital or university | `not_a_place` (name starts "Former", 旧址, or Wikidata closure date) |
| Walk over 1.5 km, station that doesn't exist | a stale `places_auto.json` or a renamed station: rerun `wd_places.py --cached`, then `build_region.py` |
| Exit letter that isn't a letter/number | `exit_letter()` in `source/tools/osm_exits.py` |

Fix the cause in the script, never by hand-editing `places_auto.json` or `exits_osm.json` — the next monthly refresh would
bring the problem back. Add a test case for it first (the owner's standing practice: a failing test, then the fix).

**Warnings (read them, decide, don't block):** bracketed notes in names, generic one-word names, capital-letter
abbreviations (PLA hospitals), "former"/ruins sites (usually fine — museums and memorials), hand-written places now told
to walk over 1 km, exits with no street, cities with few places or no exits. When a warning is clearly wrong for a
traveller, treat it like a blocking one; otherwise mention the count in your report and move on.

## Judging things the script can't

The script checks patterns. Before calling a data change good, also spot-check like a traveller: pick 2–3 cities you
changed, open their entries (`--city CODE --all`), and ask of a handful of places "would I want this in search, at this
station, with this exit?" Things that have slipped through before: ancient vanished cities (Khanbaliq), rides inside
Disneyland, single halls of the Forbidden City, Zhongnanhai (a closed government compound — on `SKIP` in wd_places.py),
the city itself listed as a place. Wikidata's "dissolved"/"settlement" labels are unreliable on their own (Old Summer
Palace is "dissolved", Olympic Green a "settlement"), so don't filter on them alone.

## Reporting

Tell the owner in plain words: how many problems, the two or three that matter to a traveller with an example each, and
what you did about them. No jargon (they read on a phone, not a terminal).
