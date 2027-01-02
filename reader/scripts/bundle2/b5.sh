j(){ while [ $(jobs -r | wc -l) -ge 4 ]; do wait -n; done; }
cd $S/b5; P=$S/venv/bin/python
for m in who model fill2; do j; timeout 290 $P $S/b2s/misc.py $m > $S/b2s/m.$m.b5 2>&1 & done
j; timeout 500 $P $S/b2s/inact.py 40 84 > $S/b2s/ib.40.b5 2>&1 &
j; timeout 560 $P $S/b2s/fight2.py seam 4 1 > $S/b2s/f3.b5 2>&1 &
for a in "merchant-brig 2 seam" "cutter 1 seam" "topsail-schooner 1 touch" "corvette-20 4 touch"  "frigate-36 6 seam"; do j; timeout 400 $P $S/b2s/water.py both $a > "$S/b2s/w.${a// /-}.b5" 2>&1 & done
wait
