cd $(dirname $0)/..; while ! [ -e jn54/u.done ]; do sleep 5; done
(for p in falmouth plymouth; do for w in 337.5 0 22.5 45 315 292.5; do echo "$p $w"; done; done) | xargs -P2 -I{} sh -c 'timeout 3000 v311b/bin/python jn54/w675.py p1 {} >> jn54/w675.txt 2>&1'
(cd p1; timeout 3000 ../v311b/bin/python -m pytest -q -n3 -p no:cacheprovider tests/test_close_ahead.py tests/test_course_with_water.py tests/test_no_room_to_wear.py tests/test_queued_wear.py tests/test_sight.py > ../jn54/t675.txt 2>&1
timeout 3000 ../v311b/bin/python -m pytest -q -n3 -o addopts= -p no:cacheprovider tests/test_known_truths.py -k "fake_captain or intent or merchant" > ../jn54/t675b.txt 2>&1)
touch jn54/w.done
