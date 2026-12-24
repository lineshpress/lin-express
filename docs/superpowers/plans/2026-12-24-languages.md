# Languages Implementation Plan

> **For agentic workers:** built inline by the author of the spec (Method 1), one independent review at the end.

**Goal:** the whole app in Simplified Chinese, switchable, offline; Khmer ready to add later but not offered.

**Architecture:** `window.LG` (defined before the app script) holds the language, the dictionary and three helpers. The dictionary is
built by `source/tools/lang.py` from `source/lang/zh.json` plus patterns and inlined by `build.py`.

**Spec:** docs/superpowers/specs/2026-12-24-languages-design.md

## Global constraints
- English output is unchanged, character for character: all 14 existing suites pass untouched.
- Both names wherever English shows both. Khmer is not offered anywhere in the app.
- No language name, person's name or email outside existing text.

## Interfaces
- T`Ride ${n} stops` → key `Ride {0} stops`; `Td(str)` → whole-string lookup for data; both return English when missing and record it in `LG.miss`.
- `one(s)` → the single name to show (`s.en` or `s.zh`); `lnm(l)` → a line's name in this language.
- `python3 source/tools/lang.py --check` prints `ok`; `node source/tools/lang.js /tmp/shots` prints `ERR []`.

## Review focus
1. A saved `lin-lang` the app doesn't know (`km`, junk) → English, no crash.
2. Storage blocked → English, app works, choosing a language doesn't loop reloading.
3. Changing language during first set-up → set-up is still there, in the new language, choices kept.
4. A downloaded city with older data whose text has no translation → English text, never blank or "undefined".
5. Offline (service worker) reload in Chinese → still Chinese.

## Tasks
- [x] 1 Engine: `lang.py`, `LG`, page text, settings row, set-up row, reload. Test `lang.js l1`.
- [x] 2 Every phrase in the scripts through T/Td; names and lines. Tests: old suites, `lang.js l2` (trip, guide, staff card, share, speech).
- [x] 3 The Chinese: `source/lang/zh.json` for the app and the data; `lang.py --check` ok; `lang.js l3` (every tab, no English left).
- [x] 4 Khmer draft kept; handbook, README, ship script run both checks.
- [ ] 5 Review, one fix pass, ship, update the artifact.
