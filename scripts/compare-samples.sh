#!/usr/bin/env bash
# Capture live vs rebuilt pages in headless Chrome and compare them (pixel strips + element
# rects/styles). Usage: bash scripts/compare-samples.sh <width> <path>...   (preview on :4377)
W=$1; shift
LIVE=https://www.keswickequineclinic.com
LOCAL=${LOCAL:-http://127.0.0.1:4377}
mkdir -p client-docs/shots/s
run() { local p=$1 n; n=$(echo "${p#/}" | tr '/' '~'); n=${n:-index}
  timeout 200 node scripts/cdp-shot.mjs "$LIVE$p" "$W" "client-docs/shots/s/live-$W-$n" >/dev/null 2>&1
  timeout 200 node scripts/cdp-shot.mjs "$LOCAL$p" "$W" "client-docs/shots/s/mine-$W-$n" >/dev/null 2>&1; }
i=0; for p in "$@"; do run "$p" & i=$((i+1)); [ $((i % 4)) -eq 0 ] && wait; done; wait
for p in "$@"; do n=$(echo "${p#/}" | tr '/' '~'); n=${n:-index}
  echo "== $W $p"; python -X utf8 -I scripts/compare-shots.py "client-docs/shots/s/live-$W-$n" "client-docs/shots/s/mine-$W-$n" 2>&1 | grep -v "only live" | head -8; done
