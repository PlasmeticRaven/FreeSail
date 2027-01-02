cd $(dirname $0)/..; P=../v311b/bin/python
(cd p1; timeout 2500 $P -m pytest --slow -n 3 -p no:cacheprovider tests/test_lateen_gale.py tests/test_xebec.py tests/test_lateen_trim.py tests/test_shorten_sail_refusal.py > ../lg53/old-on-new.txt 2>&1)
(cd b1; timeout 2500 $P -m pytest --slow -n 3 -p no:cacheprovider tests/test_lateen_gale.py tests/test_xebec.py tests/test_lateen_trim.py tests/test_shorten_sail_refusal.py tests/test_rough_play.py > ../lg53/new-on-new.txt 2>&1)
touch lg53/p.done
