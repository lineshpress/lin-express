---
name: lin-express-ship
description: Ship Lin Express — build, run every test and the data check, put it on the live site (GitHub Pages), confirm the live version, and update the claude.ai artifact. Use whenever a Lin Express change is finished and should reach the owner's phone, when asked to "ship", "deploy", "push", "make it live", "update the app/artifact", or to check a change still passes everything, even partway through work ("does it all still pass?").
---

# Ship Lin Express

The owner uses the app on a Samsung Android phone from the live site, and also opens the claude.ai artifact. A change is done only when
both show it. This skill does the whole release with one script and one artifact call, so nothing gets skipped.

## 0. Name it

A big update (X.Y) also needs a look at `source/first.json`, the page for new people: the build stops until its `for` names that update.
Every release that changes the app needs an entry on top of `source/news.json` (names and rules: the handbook's "Update names"; format: `source/tools/news.py`):
something new to try = the next `X.Y` with `"big": true`, a title and cards; fixes, new data and small improvements = `X.Y.Z` with one line each
(`new`, `better`, `fixed`, `maps`). English and Chinese, in words a friend understands, the date of the release. `ship.sh --push` refuses without it.

## 1. Check it (no push)

```bash
bash .claude/skills/lin-express-ship/scripts/ship.sh            # add --data if place/exit/city data or build_region inputs changed
```

It builds (`build.py`; with `--data` first `build_region.py`), runs the data check, the check that every line and station is really in use (`line_status.py`; when it stops the release, look the line up and answer it as the handbook's "Is it running?" says), the notices check (`notices.py`), the Python tests, the Playwright
suites (`suites.sh`: four at a time, `updbtn` last and alone) against a local copy on port 8765 (it starts and stops its own server if none is running), then `searchcheck.js`
and `audit.py` (`--quick` skips those two, ~2 min saved — only for quick in-between checks, never for the real ship).
About 4 minutes. It stops at the first failure and prints the log path: read the log, fix the cause, run again.

A failure is information, not an obstacle: never loosen a test, the data check or the line status check to get through. If a test is wrong
because the app intentionally changed, update the test in its own clearly described change and say so to the owner.

Run it while you work as often as you like. Once everything is committed you can go straight to step 3 — the `--push`
run repeats every check anyway, so there is no need to run both back to back.

## 2. Commit

Commit everything the build produced along with the source (index.html, sw.js, packs/, maps/, source/data_*.json,
source/build/ is gitignored). Commit message: plain English summary line, a short body of what a traveller notices, then
the attribution lines this session's system instructions give (they change by session — copy them from there, never
from an old commit, and never put a model name in the message). Use:

```bash
git -c user.name="Claude" -c user.email="noreply@anthropic.com" commit -m "..."
```

Work on a feature branch for anything bigger than a small fix; the script fast-forwards it onto the live branch.

## 3. Push and confirm live

```bash
bash .claude/skills/lin-express-ship/scripts/ship.sh --push     # repeat --data if you used it in step 1
```

Re-runs every check, refuses if anything is uncommitted, fast-forwards your branch onto `main-/-(root)` (the live branch
— its name really contains `-/-(root)`), fetching the live branch first and refusing if it has commits yours lacks), pushes with retries, waits for the GitHub Pages deployment of that commit, and
checks `https://lineshpress.github.io/lin-express/sw.js` serves the new version. If the branch doesn't fast-forward
(someone else pushed), rebase it onto `origin/main-/-(root)` and run again — never force-push the live branch.

Pushing to the live branch publishes to everyone using the site. In this project the owner has asked for finished work to
go live as part of "done", so shipping a change they asked for needs no extra question. Do ask first for anything they
didn't ask for, or anything that removes features or data.

## 4. Update the artifact

The artifact tools (`list_files`, `publish_files`, from the claude-artifacts server) are often deferred: load them with
ToolSearch `select:mcp__claude-artifacts__list_files,mcp__claude-artifacts__publish_files` first.

The artifact is the single-file build `source/build/lin-express.html` (maps inlined), slug
`e144384b-349f-467d-a61e-017b166c7313`.

1. `list_files` on the slug → its `version` is the base version.
2. `publish_files` with `slug`, `base_version`, `files: [{as: "index.html", path: "<repo>/source/build/lin-express.html"}]`,
   and the name as `label` ("Beta 1.1"). Leave `title`/`icon` out (kept).
3. If it reports a conflict, someone changed it: read it, keep their changes, retry.

Tell the owner you "updated the artifact" — not "published" it (it stays private to them).

## 5. Tell the owner

In plain words, for someone reading on a phone: the name of the release, what changed for them, that it's live, and that the app picks it up via
Help → "Offline, install & updates" → "Check for updates" (or reopening it). Downloaded cities whose pack changed are offered the update. Mention
anything you left undone or decided on their behalf.

## If a release goes wrong

Undo with a new commit, never by rewriting the live branch: `git revert <commit>` (on a branch), then ship again as above.
Keep the list going forward: leave the bad release's entry out and put a new `X.Y.Z` on top that says what was taken back.
Phones pick up the reverted version like any update. The artifact follows when you update it from the rebuilt
`source/build/lin-express.html`. Tell the owner what broke and that it's rolled back.

## Setup notes

The Playwright suites use the machine's preinstalled Chromium through `require('playwright')` — don't run
`playwright install`. Python needs pillow, pypinyin, pyarrow and opencc-python-reimplemented (the cloud environment's
setup script installs the last three; `pip install` any that are missing). The Safari-engine check needs `webkit2gtk-driver` and `xvfb` (apt; also in the
setup script).
