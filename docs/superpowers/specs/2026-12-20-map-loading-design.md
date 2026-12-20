# Faster system maps: WebP + instant preview

## Why
New users open the Maps tab and wait on "Loading map…": each city map is one large JPEG
(Guangzhou 1.3 MB, Shenzhen 1.2 MB) that must download and decode before anything shows,
while the first-visit offline save is downloading all 4 MB of built-in maps at the same time.

## Goals
- A map appears within about a second the first time the Maps tab is opened.
- Smaller downloads: built-in maps about 4 MB → 2 MB, all city maps about 18 MB → 9 MB.
- Works offline exactly as today once saved.

## Non-goals / anti-goals
- No tiled maps (considered; little gain once maps are saved offline, much more complexity).
- Never replace or redraw official maps: same image, same pixel size, only saved as WebP.
- Never show a soft map as the final result: the full-size map always replaces the preview.

## Approaches considered
1. **WebP full-size + small preview (chosen):** preview shows at once, full map swaps in.
2. WebP only: half the wait, still a blank wait on slow connections.
3. Tiles: smoother deep zoom on old phones, but ~240 files per city and harder offline saving.

## Design
- Masters stay as they are in `source/maps/*.jpg` (originals kept). The build makes, per map:
  `NAME.webp` (full size, quality 80) and `NAME-pre.webp` (longest side 1000 px, quality 60).
  Built-in maps go to `maps/`, city maps to `packs/maps/`. The old `.jpg` copies are no
  longer published.
- Map metadata carries the full width and height, so the viewer can lay out the preview at
  full size and swap the sharp image in without the map jumping.
- Maps tab: on opening a map, show the preview immediately (small "Sharpening…" chip), load
  and decode the full map, then swap it in at the same position and zoom. If the full map
  fails, the preview stays with the existing "Could not load" message.
- Offline save: the service worker caches previews and full maps for built-in cities.
  Downloaded cities store both images with the pack. A pack's version must change when its
  map changes, so phones that saved a JPEG map pick up the WebP one automatically.
- Single-file artifact build embeds the WebP full maps (no preview needed).
- Update tool and map scripts keep working with the new file names.

## Left to the builder
Exact cache order, chip styling, and how the pack version folds in the map's hash.
