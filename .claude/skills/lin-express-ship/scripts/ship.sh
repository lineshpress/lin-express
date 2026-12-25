#!/usr/bin/env bash
# Lin Express: build, test, and (with --push) put it on the live site and confirm it is live.
#
#   bash .claude/skills/lin-express-ship/scripts/ship.sh            build + every test + data check (no push)
#   bash .claude/skills/lin-express-ship/scripts/ship.sh --data     also rebuild source/data_region.json first
#   bash .claude/skills/lin-express-ship/scripts/ship.sh --push     ...then merge into main-/-(root), push, wait for
#                                                                   GitHub Pages and check the live site's version
#   --quick   skip the two slow checks (searchcheck.js, audit.py)
#
# Stops at the first failing stage. Logs: $LOGS (default /tmp/lin-ship), screenshots: $SHOTS (default /tmp/lin-ship/shots).
# Commit your work before --push: the script refuses to push with uncommitted changes, so nothing ships by accident.
set -uo pipefail
ROOT=$(git rev-parse --show-toplevel) || exit 1; cd "$ROOT"
LIVE_BRANCH='main-/-(root)'; SITE='https://lineshpress.github.io/lin-express'; REPO='lineshpress/lin-express'
LOGS=${LOGS:-/tmp/lin-ship}; SHOTS=${SHOTS:-$LOGS/shots}; mkdir -p "$LOGS" "$SHOTS"
DATA=0; PUSH=0; QUICK=0
for a in "$@"; do case $a in --data) DATA=1;; --push) PUSH=1;; --quick) QUICK=1;; *) echo "unknown option $a"; exit 2;; esac; done
# one at a time: two runs at once share the logs and the computer, and fail for no reason
exec 9> "$LOGS/.lock"; flock -n 9 || { echo 'SHIP STOPPED: another ship.sh is still running'; exit 1; }
say() { printf '\n== %s\n' "$*"; }
fail() { printf '\nSHIP STOPPED: %s\n' "$*"; exit 1; }

# 1. build ------------------------------------------------------------------------------------------------
if [ $DATA = 1 ]; then say 'data_region.json'; python3 source/tools/build_region.py > "$LOGS/build_region.log" 2>&1 || { tail -20 "$LOGS/build_region.log"; fail 'build_region.py'; }; tail -2 "$LOGS/build_region.log"; fi
say 'build'
python3 source/tools/build.py > "$LOGS/build.log" 2>&1 || { tail -20 "$LOGS/build.log"; fail 'build.py'; }
VER=$(grep -o "lin-express-[0-9a-f]*" sw.js | head -1); echo "built $VER"

# the name of this version (source/news.json): a changed app needs a new one
say 'the name of this version'
git fetch -q origin "refs/heads/$LIVE_BRANCH" && { git show FETCH_HEAD:news.json > "$LOGS/live-news.json" 2>/dev/null || echo '[]' > "$LOGS/live-news.json"; git show FETCH_HEAD:sw.js > "$LOGS/live-sw.js"; } || fail 'could not fetch the live version'
python3 source/tools/news.py --named "$LOGS/live-news.json" "$LOGS/live-sw.js" sw.js || { [ $PUSH = 0 ] || fail 'it needs a name'; }

# 2. data check -------------------------------------------------------------------------------------------
say 'data check'
python3 .claude/skills/lin-express-data-check/scripts/check_data.py > "$LOGS/data_check.md" 2>&1; rc=$?
grep -E '^## ' "$LOGS/data_check.md"
[ $rc = 0 ] || { grep -A20 '^## BLOCKING' "$LOGS/data_check.md" | head -20; fail "data check found blocking problems (full report: $LOGS/data_check.md)"; }

say 'is every line running, is every station open?'
python3 source/tools/line_status.py > "$LOGS/line_status.log" 2>&1 || { head -40 "$LOGS/line_status.log" | cut -c1-300; fail 'a line or station without proof: look it up, put the app right, then answer it in source/line_status.json (see the handbook)'; }
cat "$LOGS/line_status.log"

say 'languages'
python3 source/tools/lang.py --check || fail 'Chinese is missing or out of step (see above): add it to source/lang/zh.json'

say 'service notices'
python3 source/tools/notices.py || fail 'notices.json has problems (see above)'

# 3. tests ------------------------------------------------------------------------------------------------
say 'python tests'
for t in test_webp_maps test_exits_places test_exits_zh test_notices test_news test_line_status test_rail_times; do
  python3 source/tools/$t.py > "$LOGS/$t.log" 2>&1 && tail -1 "$LOGS/$t.log" | grep -qx ok && echo "$t ok" || { tail -15 "$LOGS/$t.log"; fail "$t"; }
done

SERVER=
if ! curl -s -o /dev/null -m 3 http://localhost:8765/index.html; then
  python3 -m http.server 8765 > /dev/null 2>&1 9>&- & SERVER=$!; sleep 1
fi
trap '[ -n "$SERVER" ] && kill $SERVER 2>/dev/null' EXIT

say 'app tests (Playwright, local copy at http://localhost:8765)'
LOGS="$LOGS" SHOTS="$SHOTS" bash .claude/skills/lin-express-ship/scripts/suites.sh || fail 'an app test (see above)'
say 'what looks different from the live version (default look)'
git fetch -q origin "refs/heads/$LIVE_BRANCH" && git show FETCH_HEAD:index.html > "$LOGS/live.html" && timeout 100 node source/tools/samelook.js "$LOGS/live.html" 2>&1 | cut -c1-500 | tee "$LOGS/samelook.log" || echo 'NOT COMPARED with the live version'
say "the engine of Safari on the iPhone (WebKit)"
if command -v WebKitWebDriver >/dev/null && command -v Xvfb >/dev/null; then
  timeout 120 node source/tools/webkit.js "$SHOTS" > "$LOGS/webkit.log" 2>&1 || { grep '^FAIL\|^ERR' "$LOGS/webkit.log"; fail 'webkit.js'; }
  echo "webkit ok ($(grep -c '^ok' "$LOGS/webkit.log") checks)"
else echo 'NOT CHECKED: WebKit is missing. apt-get update; apt-get install -y --no-install-recommends webkit2gtk-driver xvfb. Then run ship again, or tell the owner it was skipped.'; fi
if [ $QUICK = 0 ]; then
  say 'search check (every station findable) and network audit'
  timeout 900 node source/tools/searchcheck.js > "$LOGS/searchcheck.log" 2>&1
  grep -q ' 0 not offered' "$LOGS/searchcheck.log" && grep -q ' 0 searches missed' "$LOGS/searchcheck.log" || { tail -15 "$LOGS/searchcheck.log"; fail 'searchcheck.js'; }
  tail -2 "$LOGS/searchcheck.log"
  python3 source/tools/audit.py > "$LOGS/audit.log" 2>&1 || { tail -20 "$LOGS/audit.log"; fail 'audit.py'; }
  echo 'audit ok'
fi

# tests write screenshots into the folder they're run from when not given one: keep them out of the repository
for f in *.png undefined; do case $f in icon-*.png|apple-touch-icon.png) ;; *) [ -e "$f" ] && ! git ls-files --error-unmatch "$f" >/dev/null 2>&1 && mv "$f" "$SHOTS/" ;; esac; done

if [ $PUSH = 0 ]; then
  say 'all checks passed'
  git status --short | head -20
  echo "(not pushed: run again with --push once the changes are committed)"; exit 0
fi

# 4. push -------------------------------------------------------------------------------------------------
say 'push'
[ -z "$(git status --porcelain)" ] || { git status --short | head -20; fail 'uncommitted changes (commit them, including the built files, then run again)'; }
BR=$(git branch --show-current)
git fetch -q origin "refs/heads/$LIVE_BRANCH" || fail "could not fetch $LIVE_BRANCH"
git merge-base --is-ancestor FETCH_HEAD HEAD || fail "the live branch has commits this branch lacks: git rebase FETCH_HEAD (after: git fetch origin \"$LIVE_BRANCH\"), test, run again"
if [ "$BR" != "$LIVE_BRANCH" ]; then
  git show-ref -q --verify "refs/heads/$LIVE_BRANCH" || git branch -q "$LIVE_BRANCH" FETCH_HEAD
  git switch -q "$LIVE_BRANCH" && git merge -q --ff-only "$BR" || { git switch -q "$BR"; fail "$BR does not fast-forward onto $LIVE_BRANCH"; }
fi
HEAD=$(git rev-parse HEAD)
ok=0; for i in 1 2 3 4; do
  git -c push.negotiate=true push -q origin "HEAD:refs/heads/$LIVE_BRANCH" && ok=1 && break; sleep $((2 ** i))
done
[ $ok = 1 ] || fail 'push failed 4 times'
[ "$BR" != "$LIVE_BRANCH" ] && { git -c push.negotiate=true push -q origin "$BR" || true; git switch -q "$BR"; }
echo "pushed ${HEAD:0:7} to $LIVE_BRANCH"

# 5. wait for GitHub Pages, then check the live site ---------------------------------------------------------
say 'waiting for the live site (GitHub Pages)'
state=; for i in $(seq 1 40); do
  sleep 15
  d=$(gh api "repos/$REPO/deployments?per_page=5" --jq ".[] | select(.sha==\"$HEAD\") | .statuses_url" 2>/dev/null | head -1)
  [ -n "$d" ] && state=$(gh api "$d" --jq '.[0].state' 2>/dev/null)
  [ "$state" = success ] && break; [ "$state" = failure ] || [ "$state" = error ] && fail "Pages deployment $state"
done
[ "$state" = success ] || fail "deployment not finished after 10 minutes (last state: ${state:-none}); check again with: gh api repos/$REPO/deployments?per_page=1"
for i in 1 2 3 4 5 6; do LIVE=$(curl -s -m 20 "$SITE/sw.js?x=$RANDOM" | grep -o "lin-express-[0-9a-f]*" | head -1); [ "$LIVE" = "$VER" ] && break; sleep 20; done
[ "$LIVE" = "$VER" ] || fail "live site still serves ${LIVE:-nothing}, expected $VER (CDN cache: try again in a few minutes)"
echo "LIVE: $SITE serves $VER"
echo
echo "Next: update the claude.ai artifact from source/build/lin-express.html (see the skill)."
