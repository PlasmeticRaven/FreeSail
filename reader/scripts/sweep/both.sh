# new tests on old data: a throwaway copy of the base with the sweep's tests; and old tests on new data
rm -rf $S/sw/nb $S/sw/on; cp -r $S/se $S/sw/nb; cp -r $S/ss $S/sw/on; rm -f $S/sw/nb/.git $S/sw/on/.git
cp $S/ss/tests/test_{ports,chart,islands,tackle_orders,known_truths}.py $S/sw/nb/tests/; cp $S/se/tests/test_{ports,chart,islands,tackle_orders,known_truths}.py $S/sw/on/tests/
