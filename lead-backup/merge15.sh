#!/bin/bash
# merge15.sh: makes the stage 15 merge in the scratch worktree wtM15 from the trunk's HEAD. Pushes nothing.
S=/tmp/claude-0/s/169115068804/scratchpad
cd /home/user/FreeSail || exit 2
[ -e $S/wtM15 ] && { echo "wtM15 EXISTS"; exit 2; }
[ -n "$(git status --short)" ] && { echo "TRUNK NOT CLEAN"; exit 2; }
git worktree add -q --detach $S/wtM15 HEAD && cd $S/wtM15 || exit 2
TR="

Co-Authored-By: Claude Fable 5.2 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01DTAvj6mwzAZMm2fER1Bi3U"
m(){ git merge -q --no-ff -m "Merge $1: $2 (stage 15, green on six Linux shards)$TR" $1 >/dev/null || { echo "MERGE FAILED $1"; git status --short | head; exit 1; }; }
m 63a381e1f42c54a56dfd9e78c69bf10840d08679 "the ships session's carried fault 559: by night a ship answers with her book's light, and a signal's lights are seen"
m 188c69f7831f546687d5b741309042fd6910ce30 "package 154: an observer's look moves no ship's weather (carried faults 568 and 574, and the successor)"
m a1133bbe6ab48e86d60ceb422fc68f43be1958e9 "package 152: a word to leave is heard in the game it was said of; told before it is seated; carried fault 551's mend"
m 8c9ded9f8de91c460ee8e30b3d9f4e8701c7f64d "package 152: a stand-down is remembered for its own seating alone (carried fault 593)"
m becf3332daa8660379ec44c418c3434119e632a0 "the ships session's carried fault 605: Ctrl-C with no station seated saves what has been played"
m cc6e5d389d064e742c1b7d1854e9702401a4bb27 "package 153, group A: the captain, the officer of the watch and leave"
git log --format='%h %s' -6 | cut -c1-140
echo "non-docs diff vs the tested join 940c32497 (nothing below = the same):"
git diff --stat 940c32497493ba2c5a7e0afc7eba504e7f4385e8 HEAD -- . ':(exclude)docs' | tail -3
echo "merge tip: $(git rev-parse HEAD)"
