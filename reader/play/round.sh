#!/bin/bash
# plays the named cases side by side (four at a time) and prints them from the first typed line
cd "$(dirname "$0")/../.."; mkdir -p reader/play/out
printf '%s\n' "$@" | xargs -P4 -I{} sh -c 'timeout 300 python3 reader/play/play.py reader/play/case{}.txt > reader/play/out/case{}.log 2>&1'
for c in "$@"; do echo "######## $c"; awk '/^>>> |^## /{p=1} p' reader/play/out/case$c.log | awk '/^>>> /{q=substr($0,5); print; next} $0==q{q="\001";next} NF'; done
