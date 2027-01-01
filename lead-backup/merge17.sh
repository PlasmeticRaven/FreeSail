#!/bin/bash
# merge17.sh: makes the stage 17 merge in the scratch worktree wtM17 from the trunk's HEAD. Pushes nothing.
S=/tmp/claude-0/s/169115068804/scratchpad
cd /home/user/FreeSail || exit 2
[ -e $S/wtM17 ] && { echo "wtM17 EXISTS"; exit 2; }
[ -n "$(git status --short)" ] && { echo "TRUNK NOT CLEAN"; exit 2; }
git worktree add -q --detach $S/wtM17 HEAD && cd $S/wtM17 || exit 2
TR="

Co-Authored-By: Claude Fable 5.2 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01DTAvj6mwzAZMm2fER1Bi3U"
m(){ git merge -q --no-ff -m "Merge $1: $2 (stage 17)$TR" $1 >/dev/null || { echo "MERGE FAILED $1"; git status --short | head; exit 1; }; }
m 31ed1ebdc4ed253ad76d9fa225c659a23f32f53d "package 148's bundle: the long line (a seat held again and the book of seats, carried fault 526; the director's stand-down and the station's last word, 519; the owner's words on a held stand-by), a seat never ended by hours no session ran (580, with 596), and the join above package 152's line"
m c70e58a4013815b5f5e689fd359c3a8daa87e48e "the ships session's which sail is meant: the guns and the boarders ask and never guess between two alike, and a friend is never taken unasked (carried fault 565)"
git log --format='%h %s' -2 | cut -c1-170
echo "non-docs diff vs the tested join 86436bc0e (the boat's view's test file alone is expected):"
git diff --stat 86436bc0e85060e678918bcd31adc2a9293655dd HEAD -- . ':(exclude)docs' | tail -4
echo "merge tip: $(git rev-parse HEAD)"
