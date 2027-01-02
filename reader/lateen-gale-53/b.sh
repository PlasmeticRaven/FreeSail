cd $(dirname $0)/..; while ! [ -e lg53/a.done ]; do sleep 5; done
(cd lg53/t0 && ../../v311b/bin/python tools/rough_play.py --seeds 400-447 > ../rough-trunk4.txt 2>&1; ../../v311b/bin/python tools/rough_play.py > ../rough-trunk72.txt 2>&1)
(cd b1 && ../v311b/bin/python tools/rough_play.py --seeds 428,429,416,444,445,409,446,430 --story > ../lg53/story.txt 2>&1)
touch lg53/b.done
