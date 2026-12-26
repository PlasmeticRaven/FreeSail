S=/tmp/claude-0/s/216819874483/scratchpad; cd $S; rm -f M2.done
while [ ! -e B1.done ]; do sleep 10; done
rm -rf d49_new.tmp; sh D49n.sh gD d13_new 2 $S/days13.lst; sh D49n.sh topold d13_old 2 $S/days13.lst; date -u > M2.done
