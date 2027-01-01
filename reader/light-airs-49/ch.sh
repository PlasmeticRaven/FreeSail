cd $(dirname $0); S=$(dirname $PWD)
while ! [ -e nf.done ]; do sleep 5; done
for c in "chase-close 3" "chase-lee 3" "chase-wind 3" "chase-abeam 3" "chase-close 1" "chase-close 6" "chase-lee 6" "chase-wind 6" "convoy 1" "convoy 3" "convoy 6" "passage 1" "passage 3" "passage 6" "six 3" "chase-close 3 2" "chase-lee 6 2"; do for t in b0 b1; do echo "$t $c"; done; done | xargs -P4 -I{} sh -c 'set -- {}; timeout 2400 ../v311b/bin/python ch49.py '$S'/$1 $2 $3 $4 > ch-$1-$2-$3-$4.txt 2>&1'
touch ch.done
