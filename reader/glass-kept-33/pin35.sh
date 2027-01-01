S=SCRATCH
for t in c1 c0; do cd $S/$t; timeout 7000 ../v311b/bin/python -m pytest -q --slow -o addopts= -p no:cacheprovider tests/test_known_truths.py -k "7_155 or schooner_on_an_intent_alone_at_seed_7" > ../out35/pin-$t-a.txt 2>&1
timeout 7000 ../v311b/bin/python -m pytest -q --slow -o addopts= -p no:cacheprovider tests/test_captain_trials.py tests/test_captains.py tests/test_trials_144.py -k "thick or glass or (7_923 and rules and (landfall or tideway))" > ../out35/pin-$t-b.txt 2>&1; done; touch $S/out35/pin.done
