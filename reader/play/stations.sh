#!/bin/bash
# plays the named station scripts side by side, from the repository's root
cd "$(dirname "$0")/../.."; mkdir -p reader/play/out
printf '%s\n' "$@" | xargs -P4 -I{} sh -c 'ulimit -v 6000000; HOME=$(mktemp -d) timeout 240 python3 reader/play/station.py reader/play/station{}.txt > reader/play/out/station{}.log 2>&1'
for c in "$@"; do echo "######## $c"; python3 reader/play/view.py reader/play/out/station$c.log 9 | grep -vE "is told, reason> (the interval|a notable event)|^Advanced|Stand clear|best bower" | cut -c1-520; done
