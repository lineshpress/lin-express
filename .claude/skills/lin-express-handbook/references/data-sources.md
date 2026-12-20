# Data sources for Lin Express (as seen from the cloud sessions)

The cloud environment ("China travels") allows only listed hosts. Besides GitHub and package registries it allows:
`lineshpress.github.io` (live site), `en.wikipedia.org`, `zh.wikipedia.org`, `www.wikidata.org`, `query.wikidata.org`,
`commons.wikimedia.org`, `upload.wikimedia.org`, `qlever.cs.uni-freiburg.de`, `qlever.dev`, `overpass-api.de`,
`download.geofabrik.de`, `tile.openstreetmap.org`, and AWS S3 (`*.amazonaws.com`). Anything else is refused by the
proxy ("Host not in allowlist") — ask the owner to allow a new host rather than working around it; they've said yes to
such requests before.

| Source | Used for | Behaviour from this cloud | Tool(s) |
|---|---|---|---|
| QLever OSM (`qlever.cs.uni-freiburg.de/api/osm-planet`, `action=tsv_export`) | Subway entrances, OSM queries | Fast and reliable. Area-containment queries (`osmrel:…`) returned nothing for China: query worldwide and filter by the China box locally | `osm_exits.py` |
| Wikidata Query Service (`query.wikidata.org/sparql`) | Places, city lines, flags | Works. Occasional 502/500 on big areas (split the box in quarters) and 429 (honour `Retry-After`). Send a descriptive User-Agent | `wd_places.py`, `city_wikidata.py`, `add_city.py` fallback |
| QLever Wikidata (`qlever.dev/api/wikidata`) | Same as above, faster | Often answers 429 to this machine; tools fall back to WDQS | `add_city.py`, `wd_prefetch.py` |
| OSM planet on AWS (`s3://osm-pds`, public, weekly) | Metro/tram/rail routes for every city | Works; `osm_routes.py` reads only the parts it needs (~10 min) | `osm_routes.py` → `osm_check.py`, `update_check.py` |
| Overture Maps on S3 (`overturemaps-us-west-2/release/<date>/…`) | Station extracts (`theme=transportation`) and street names for exits (`type=segment`, 128 files, ~73 GB) | Works; skip files and row groups by their bbox statistics, never download whole. Release folder names change — list the bucket for the newest | `osm_extract.py`, `osm_exits.py` |
| Overpass (`overpass-api.de`) and Geofabrik extracts | OpenStreetMap, second route | Kept on purpose (owner's decision) as alternatives when QLever or S3 fail | — |
| en.wikipedia | Station lists, coordinates, exits (Guangdong, HK) | Works | `parse*.py`, `coords_*.py`, `exits_fetch.py` |
| zh.wikipedia | — | Rate-limited (429) from this cloud: don't plan on it | — |
| Wikimedia Commons | System maps | Works | maps |
| Rail Map Painter gallery (GitHub, GPL-3.0) | Community system maps | Works (shallow git clone). Never replaces an official map | `rmp_maps.py` |

Caching: every downloader writes to `source/.cache/` (gitignored) and has a `--cached` (rebuild from the saved
downloads) and usually a `--fetch-only` mode. A fresh session has no caches: `--cached` then either refuses
(`osm_exits.py` without street names) or keeps the previous output for that city (`wd_places.py`). Don't "apply" a
refresh whose download failed.

Licences to credit in Help → About & sources: OpenStreetMap (ODbL), Wikidata (CC0), Wikipedia text (CC BY-SA 4.0),
Rail Map Painter maps (GPL-3.0), plus each official map's source.
