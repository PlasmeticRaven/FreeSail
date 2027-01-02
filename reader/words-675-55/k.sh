cd $(dirname $0)/..
(echo "d54.py p1 merchant"; for p in falmouth plymouth; do for w in 0 22.5 45 337.5 315 292.5; do echo "jn54/come675.py p1 $p $w"; done; done) | xargs -P3 -I{} sh -c 'timeout 3000 v311b/bin/python {} >> jn54/come.txt 2>&1'
cd p1; timeout 3000 ../v311b/bin/python -m pytest -q -n3 -o addopts= -p no:cacheprovider tests/test_course_with_water.py tests/test_no_room_to_wear.py tests/test_known_truths.py -k "water or room or fake_captain or intent_alone or 6a_intent or merchant_passage" > ../jn54/k-t.txt 2>&1
touch ../jn54/k.done
