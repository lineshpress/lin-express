# Station exits and places for the downloadable cities

## Why
Downloaded cities (48 packs, ~6,500 stations) have no "Which exit?" lists and only ~8 searchable
places each, while Guangdong, Hong Kong and Macau have both. A traveller should be able to type a sight
in any downloaded city and get off at the right station and exit. When a place still isn't known,
Help should point them straight to Amap.

## Goals
- Exit lists for every pack station where OpenStreetMap has lettered entrances (~3,000 stations).
- 20–80 searchable places per city (sights, museums, parks, temples, universities, major hospitals,
  stadiums, shopping streets), each tied to its nearest station within ~1.5 km, with the best exit.
- Help › Finding a station leads with "Not in Lin Express? Search it in Amap" and an Amap button.
- "What's missing" names the cities with no exit data.
- Refreshable from the monthly update check.

## Non-goals / anti-goals
- Built-in Guangdong/HK/Macau exits and places stay as they are (hand-written, better).
- No made-up exit descriptions: only letter, side of the station, and a real nearby street name.
- No place far from any station (> ~1.5 km) is attached to one.
- No historical events, dynasties, districts or other non-places in search.

## Approaches considered
1. **OpenStreetMap entrances + nearest named street, Wikidata places (chosen).** Automated, covers
   ~41% of stations' exits, consistent format, refreshable.
2. Chinese Wikipedia exit tables: rich text for Beijing only, inconsistent elsewhere, rate-limited from
   this cloud, Chinese-only. Rejected.
3. Hand-curating: best quality, far too slow for 48 cities. Rejected.

## Design (as approved)
- Exit line: `C · south-east · 南大街 Nan Dajie` (letter, compass side from the station centre, nearest
  named street within a short distance in Chinese + pinyin; the street part is left out when none).
- Places: from Wikidata (English + Chinese label, position, sitelink count for importance), filtered to
  place types; count scaled to city size; linked to nearest station; search words from the type.
- Route end: "For X, use exit C (about 500 m)" when exits are known; otherwise as today.
- Search offers a city's download for its places, as for stations.

## Left to the builder
Exact place-type whitelist, per-city counts, street search radius, data caching layout, and how the
monthly check triggers the refresh.
