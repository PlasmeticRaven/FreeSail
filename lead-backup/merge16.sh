#!/bin/bash
# merge16.sh: makes the stage 16 merge in the scratch worktree wtM16 from the trunk's HEAD. Pushes nothing.
S=/tmp/claude-0/s/169115068804/scratchpad
cd /home/user/FreeSail || exit 2
[ -e $S/wtM16 ] && { echo "wtM16 EXISTS"; exit 2; }
[ -n "$(git status --short)" ] && { echo "TRUNK NOT CLEAN"; exit 2; }
git worktree add -q --detach $S/wtM16 HEAD && cd $S/wtM16 || exit 2
TR="

Co-Authored-By: Claude Fable 5.2 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01DTAvj6mwzAZMm2fER1Bi3U"
m(){ git merge -q --no-ff -m "Merge $1: $2 (stage 16)$TR" $1 >/dev/null || { echo "MERGE FAILED $1"; git status --short | head; exit 1; }; }
m 2acc26a0aa0c0f9b3c46e5332544b7094d126896 "package 154: the weather's centre goes with a ship and never with who is watched (carried fault 612)"
m eb1faedcfe7140c4eeb9d1085809056c653441f0 "package 148: a station a replay has made ahead of its time holds no seat yet, and the one question asked of it everywhere (carried faults 577 and 595)"
m 12c993def0b620404a83f478091ca09a3a90dc33 "package 148: carried fault 564's line: the release given with the order; the readers' small tests"
m ccbe47c36abba2a51c0d747a1d75e5c1ffec140e "the ships session's boat's view: the view follows the boat he is in and draws her as any hull (carried fault 611), with its test's wait mended"
m 3ed16410d69476d3d6e3e3b69fe5e05b5d8f5f41 "package 154: an observer's view is given its chart back where a ship was followed at the save (carried fault 616)"
git log --format='%h %s' -5 | cut -c1-150
echo "non-docs diff vs the tested join 52fdb18fc (the boat's view's test file alone is expected):"
git diff --stat 52fdb18fc8a2f0cf6f15d4708d16a6bd5d25ad4c HEAD -- . ':(exclude)docs' | tail -4
echo "merge tip: $(git rev-parse HEAD)"
