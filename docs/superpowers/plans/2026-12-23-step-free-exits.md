# Step-free exits — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Mark step-free (♿ lift) and steps-only exits from OpenStreetMap entrance tags, hint a step-free exit to travellers arriving from a railway station or airport, and add lift phrases.

**Architecture:** `osm_exits.py` downloads `wheelchair`/`elevator` with each entrance and writes `source/exits_step.json` `{station id: {letter: 1|0}}` for every station (built-in and downloadable). `build_region.py` appends the flag as a 3rd element to each exit `[code, text, flag]`. The template reads it.

**Tech Stack:** Python 3 data tools, vanilla JS template, Playwright.

**Spec:** `docs/superpowers/specs/2026-12-23-step-free-exits-design.md`

## Global Constraints
- Step-free = `wheelchair` in yes/designated/limited, or `elevator` in yes/only → 1. `wheelchair=no` (without elevator yes/only) → 0. Otherwise no flag.
- Match by station + exact exit letter only. Exits without a flag render exactly as today.
- Copy: "♿ lift" tag; "steps" note; footer and generic hint "Most stations have a lift at one exit: follow the 无障碍电梯 (accessible lift) signs."; hint "With luggage? Exit B has a lift ♿" / "Exits B and C have a lift ♿".
- Luggage hint only when the trip starts at a station with `kind==='rail'`, a `term`, or a name containing 机场 / Airport.
- No new hosts; offline unchanged.

## Review Focus
1. Old entrance cache without the new columns (`--cached` in a fresh session) — flags simply absent, no crash. Test: Task 1 `read_entrances` on a 4-column file.
2. Exit codes like "B1/B2" or "A1" in Wikipedia lists — only exact matches flagged. Test: Task 1 apply test.
3. Two entrances with the same letter disagreeing (one step-free, one not) — the station's kept entrance (nearest) decides; no flag flip-flop. Test: Task 1 assign test.
4. Arrival at a station with no exit list at all — luggage hint still shows the generic line, nothing breaks. Test: Task 2.
5. Place exit is step-free — it is named first in the luggage hint. Test: Task 2.

---

### Task 1: Step-free flags in the data
**Files:** Modify `source/tools/osm_exits.py`, `source/tools/build_region.py`; Test `source/tools/test_exits_places.py`; Create `source/exits_step.json`.
**Produces:** `step_flag(wh: str, lift: str) -> int|None`; `read_entrances()` entries gain `'step'`; `assign()` keeps `'step'` on the kept entrance; `step_flags() -> dict[str, dict[str, int]]` (all stations, cached entrances); `main()` writes `exits_step.json` in every mode except `--fetch-only`; `build_region.py` exits become `[code, text]` or `[code, text, flag]`.
- [ ] Tests: `step_flag('yes','')==1`, `('designated','')==1`, `('limited','')==1`, `('','only')==1`, `('no','yes')==1`, `('no','')==0`, `('','')is None`, `('unknown','no') is None`; read_entrances on a 4-column temp file gives `step` None; assign keeps the nearer same-letter entrance's flag; built `data_region.json` has ≥300 flagged exits, some in `HK:` and `XA:`; every flag is 0 or 1 and on a 3-element exit.
- [ ] Run, see fail; implement; refetch entrances (`osm_exits.py --fetch-only` is not enough: use the default mode only if streets would be refetched — instead add `--entrances` mode: re-download entrances, then `--cached`); rebuild region; tests pass; data check 0 blocking.
- [ ] Commit.

### Task 2: In the app
**Files:** Modify `source/template.html`; Create `source/tools/stepfree.js`; Modify ship.sh (add `stepfree`).
**Produces:** `LX.stepExits(id) -> string[]` (step-free codes); `LX.luggageHTML(id, place) -> string`; `luggageTrip() -> bool`.
- [ ] Test `stepfree.js`: a station with flagged exits (found via `LX.EXITS`) shows `♿ lift` on those `li`s and "steps" on 0-flags; a station with exits but none step-free shows the 无障碍电梯 footer; route 广州南站 (railway, `R:广州南`) → a flagged GZ/HK station: arrival shows "With luggage?" naming its exit; same from an ordinary metro station: no hint; from a railway station to a station with no flags: generic line; Signs & words lists 无障碍电梯 and 电梯在哪里; Ask for help "Where is the lift?" card shows 请问,电梯在哪里?
- [ ] Run, fail, implement, pass; `exits.js`, `stretch.js`, `test3.js` still `ERR []`. Commit.

### Task 3: Docs, review, ship
- [ ] Handbook: step-free flags (rules, file, refresh). Ship skill suite count.
- [ ] Final opus review, one fix pass, `ship.sh --push`, artifact.
