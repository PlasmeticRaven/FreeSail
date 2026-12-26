# the wider mend of 147 (a95142b71): the 42 captains and the 49 shipped days, beside the guard's own
S=/tmp/claude-0/s/216819874483/scratchpad; cd $S; rm -f M4.*done
until [ -f N1.done ] && [ -f N2.374.done ]; do sleep 15; done
sh IN42.sh w147 in42_w147.txt 4; date -u > M4.42.done
rm -rf dl_147; sh DL.sh w147 dl_147 4 36; date -u > M4.done
