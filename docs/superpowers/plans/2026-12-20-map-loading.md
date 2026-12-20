# Faster System Maps Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Maps tab shows a map within about a second for new users, and map downloads halve, by publishing every system map as a full-size WebP plus a small WebP preview.

**Architecture:** The build converts the JPEG masters in `source/maps/` (kept, never edited) into `NAME.webp` + `NAME-pre.webp`. Map metadata carries full width/height. The Maps tab paints the preview at full layout size at once and swaps the full image in at the same position; the service worker and city downloads save both.

**Tech Stack:** Python 3 + Pillow (build), plain JS in `source/template.html`, Playwright tests in `source/tools/*.js`.

**Spec:** `docs/superpowers/specs/2026-12-20-map-loading-design.md`

## Global Constraints

- Full map: same pixel size as the master, WebP quality 80, method 6.
- Preview: longest side 1000 px, WebP quality 60, method 6.
- Masters in `source/maps/*.jpg` stay unchanged; published `.jpg` copies in `maps/` and `packs/maps/` are removed.
- The final picture is always the full map; the preview is never left as the result unless the full map fails to load.
- Official maps are not redrawn or replaced.
- Single-file artifact build embeds full WebP maps only (no preview).
- Commit with the project's attribution lines; never a model id in commits or code.

## Review Focus

- Phone that already saved a city's JPEG map: pack version must change so it refetches WebP + preview automatically (Task 2 test).
- "Save system maps" turned off: the Maps tab still shows preview then full from the network; offline it shows the existing "Could not load" message (Task 3 test).
- Switching city while a full map is loading: the late image must not replace the newly chosen city (Task 3 test).
- Full map fails to load: preview stays visible with the "Could not load" message (Task 3 test).
- User zoomed into the preview when the full map arrives: position and zoom are kept (Task 3 test).

---

### Task 1: Map export in the build (built-in maps)

**Files:**
- Create: `source/tools/webp_maps.py`
- Create: `source/tools/test_webp_maps.py`
- Modify: `source/tools/build.py`, `source/template.html` (OM entries, new `MAPINFO`)

**Interfaces:**
- Produces: `export(src: str, out_dir: str, stem: str) -> dict` returning `{'file': stem+'.webp', 'pre': stem+'-pre.webp', 'w': int, 'h': int, 'kb': int, 'prekb': int, 'hash': str}` (hash = first 8 hex of sha256 of the full WebP). Skips re-encoding when both outputs are newer than `src`.
- Produces in the page: `const MAPINFO={GZ:{pre:'maps/gz-pre.webp',w:3200,h:3200},…}` (inline build: `pre:null`). OM full-map URLs become `maps/gz.webp`.

- [ ] **Step 1: Write the failing test** `test_webp_maps.py`: export `source/maps/gz.jpg` to a temp dir; assert both files exist, full WebP size == (3200, 3200), preview longest side == 1000, full kb < 0.7 × JPEG kb, second call does not rewrite (mtime unchanged).
- [ ] **Step 2:** Run `python3 source/tools/test_webp_maps.py` → fails (module missing).
- [ ] **Step 3:** Implement `export` with Pillow (`save(..., 'WEBP', quality=…, method=6)`, `thumbnail((1000,1000))`).
- [ ] **Step 4:** Run the test → `ok`.
- [ ] **Step 5:** In `build.py`: export each of `MAPS` to `maps/`; delete stale `maps/*.jpg`; inline build embeds `data:image/webp;base64` of the full WebP; replace `/*MAPINFO*/` in the template; SW `FILES` lists `./maps/NAME.webp` and `./maps/NAME-pre.webp` for each map (previews first).
- [ ] **Step 6:** `python3 source/tools/build.py` succeeds; `ls maps` shows 12 `.webp`, no `.jpg`; `grep -c "maps/gz-pre.webp" sw.js` = 1.
- [ ] **Step 7: Commit** (`source/tools/webp_maps.py`, test, `build.py`, template, `maps/`, `index.html`, `sw.js`).

### Task 2: City maps in packs

**Files:**
- Modify: `source/tools/build_packs.py`, `source/template.html` (`fetchPack`, `pkKB`, OM.push for packs)

**Interfaces:**
- Consumes: `export()` from Task 1.
- Produces: index entry `{map:'beijing.webp', pre:'beijing-pre.webp', mapkb:int (full+pre), w, h}`; pack `meta.map` gains `file` (webp), `pre`, `w`, `h`, `hash` so the pack version changes whenever the map changes. Saved packs hold `mapBlob` (full) and `preBlob` (preview).

- [ ] **Step 1: Failing test** in `source/tools/packs.js`: after downloading XA, `HAVE.XA.mapBlob.type === 'image/webp'` and `HAVE.XA.preBlob` exists; a pack stored with an old version and a JPEG `mapBlob` is refetched on boot (seed IDB with `{...pack, v:'old', mapBlob:new Blob([],{type:'image/jpeg'})}`, reload online, wait, assert webp).
- [ ] **Step 2:** Run `node source/tools/packs.js` → those checks fail.
- [ ] **Step 3:** `build_packs.py` exports to `packs/maps/` (stem = master name without `.jpg`), removes stale `packs/maps/*.jpg`, writes the fields above. `fetchPack` fetches full and preview (both counted in progress); OM.push passes the preview (blob URL or `PKURL+'maps/'+pre`) and `w`,`h`.
- [ ] **Step 4:** Run `node source/tools/packs.js` → `ERR []`.
- [ ] **Step 5: Commit.**

### Task 3: Maps tab shows the preview first

**Files:**
- Modify: `source/template.html` (`omShow`, `#oload` chip text)
- Create: `source/tools/maps.js` (Playwright test)

**Interfaces:**
- Consumes: OM entries `[code, name, full, note, pre, w, h]` from Tasks 1–2.

- [ ] **Step 1: Failing test** `maps.js` (service workers blocked, network throttled to 400 KB/s): open Maps → within 1500 ms `#oimg` src ends `-pre.webp` and chip reads `Sharpening…`; zoom in (wheel), record `oimg.style.transform`; after the full map loads src ends `gz.webp`, chip hidden, transform unchanged. Switch to Shenzhen while Guangzhou is loading → final src is `sz.webp`. Route `**/gz.webp` to abort → preview stays and chip says `Could not load`. With `lin-nomaps=1` and offline after first load, opening an unsaved city shows the message.
- [ ] **Step 2:** Run `node source/tools/maps.js` → fails.
- [ ] **Step 3:** `omShow`: if the entry has a preview, set `onat=[w,h]`, `oimg.src=pre`, fit, show chip `Sharpening…`; decode the full image; on success (same `omCity`) set `oimg.src=full` without refitting and hide the chip; on failure keep the preview and show the existing message. No preview (inline build): current behaviour.
- [ ] **Step 4:** Run `node source/tools/maps.js` → `ERR []`.
- [ ] **Step 5: Commit.**

### Task 4: Ship

- [ ] Run `node source/tools/{test3,mob,feat,packs,dlui,updbtn,maps}.js` → all `ERR []`; `python3 source/tools/update_check.py --cached` shows no new findings from the rename.
- [ ] Commit, push, check the Pages deployment, update the artifact (single-file build).
