#!/usr/bin/env bash
# Runs the app's Playwright suites side by side (JOBS at a time). updbtn rewrites index.html, sw.js and news.json while it runs, so it
# goes last, alone.   suites.sh [name ...]   default: all.   Logs: $LOGS, screenshots: $SHOTS. Exit 1 if any suite fails.
set -uo pipefail
cd "$(git rev-parse --show-toplevel)" || exit 1
LOGS=${LOGS:-/tmp/lin-ship}; SHOTS=${SHOTS:-$LOGS/shots}; JOBS=${JOBS:-$(( $(nproc) > 4 ? 4 : $(nproc) ))}; mkdir -p "$LOGS" "$SHOTS"
ALL='plan sign lang guide packs dlui maps exits notices stretch stepfree opening test3 mob feat themes news small stops ends long taxi swfirst updbtn'
one() { t=$1; timeout 900 node source/tools/$t.js "$SHOTS" > "$LOGS/$t.log" 2>&1; rc=$?
  if [ $rc = 0 ] && grep -q 'ERR \[\]' "$LOGS/$t.log" && ! grep -q 'ERR \[.\+\]' "$LOGS/$t.log"; then echo "$t ok"
  else echo "$t FAILED (log: $LOGS/$t.log)"; tail -15 "$LOGS/$t.log"; return 1; fi; }
export -f one; export LOGS SHOTS
L=${*:-$ALL}; bad=0; side=$(printf '%s\n' $L | grep -vx updbtn || true)
[ -z "$side" ] || printf '%s\n' $side | xargs -P "$JOBS" -I{} bash -c 'one {}' || bad=1
if printf '%s\n' $L | grep -qx updbtn; then one updbtn || bad=1; fi
exit $bad
