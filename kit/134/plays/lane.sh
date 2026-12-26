#!/bin/sh
S=/tmp/claude-0/s/216819874483/scratchpad
for c in "$@"; do set -- $(echo $c | tr ':' ' '); sh $S/sc/one.sh $1 $2 $3; done
