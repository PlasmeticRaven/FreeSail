cd $(dirname $0)/../p1; while ! [ -e ../jn54/v.done ]; do sleep 3; done
(cd ../gm; timeout 3000 ../v311b/bin/python -m pytest -q -n2 -o addopts= -p no:cacheprovider tests/test_known_truths.py -k "7_519_bona" > ../jn54/tt-old.txt 2>&1) &
timeout 3000 ../v311b/bin/python -m pytest -q -n2 -o addopts= -p no:cacheprovider tests/test_known_truths.py -k "7_519 or 7_621" > ../jn54/tt-new.txt 2>&1
wait
timeout 3000 ../v311b/bin/python -m pytest -q -n0 -o addopts= -p no:cacheprovider tests/test_known_truths.py -k "pace_at_the_merchant" > ../jn54/tt-pace.txt 2>&1
timeout 3000 ../v311b/bin/python -m pytest -q -n3 -o addopts= -p no:cacheprovider tests/test_course_with_water.py tests/test_close_ahead.py tests/test_no_room_to_wear.py > ../jn54/tt-675.txt 2>&1
touch ../jn54/tt.done
