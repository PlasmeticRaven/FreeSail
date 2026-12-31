#!/bin/bash
# readshard.sh <tag> <n> <base-sha>: fetches claude/shard-<tag>-<n>, saves its files under $S/shards-<tag>/s<n>/,
# and prints: the branch tip, that the base is under it, the files above the base, RESULT, the log's lines that
# are not plain progress, the count of progress lines holding F or E, and the junit's counts. Reads only.
S=/tmp/claude-0/s/169115068804/scratchpad
TAG=$1; N=$2; BASE=$3
cd /home/user/FreeSail || exit 2
timeout 150 git fetch -q origin "claude/shard-$TAG-$N" || { echo "no branch claude/shard-$TAG-$N yet"; exit 1; }
TIP=$(git rev-parse FETCH_HEAD)
echo "== $TAG shard $N: branch tip $TIP"
git log --format='%h %s' -2 $TIP | cut -c1-200
git merge-base --is-ancestor "$BASE" $TIP && echo "base $BASE is under it" || echo "BASE $BASE IS NOT UNDER IT"
echo "files added or changed above the base:"; git diff --stat "$BASE" $TIP | tail -8
D=$S/shards-$TAG/s$N; mkdir -p $D
for f in $(git ls-tree -r --name-only $TIP shardout/ 2>/dev/null); do git show $TIP:$f > $D/$(basename $f); done
echo "-- RESULT"; cat $D/RESULT-$N.md 2>/dev/null | cut -c1-400
L=$D/shard-$N.log
if [ -s $L ]; then
  echo "-- LOG: lines that are not plain progress"
  grep -v -E '^[.sxX]+ +\[ *[0-9]+%\]$|^$' $L | grep -v -E '^[0-9.]+s (call|setup|teardown) ' | cut -c1-400 | head -150
  echo "-- progress lines holding F or E:"; grep -c -E '^[.sxXFE]*[FE][.sxXFE]* +\[ *[0-9]+%\]$' $L
fi
[ -s $D/install-$N.log ] && { echo "-- INSTALL LOG (tail)"; tail -n 25 $D/install-$N.log | cut -c1-300; }
J=$D/junit-shard-$N.xml
if [ -s $J ]; then echo "-- JUNIT"; grep -o '<testsuite [^>]*>' $J | cut -c1-300; echo "testcases $(grep -o '<testcase ' $J | wc -l) failure tags $(grep -o '<failure' $J | wc -l) error tags $(grep -o '<error' $J | wc -l) skipped tags $(grep -o '<skipped' $J | wc -l)"; fi
