cd $S/g3/b; one(){ bash $S/g3/run.sh $2 $S/g3/b/$1.yaml $S/g3/b/$1.$2 -- 7200 7200 7200 "the ground tackle" "the captain"; }; export -f one
for n in $(ls *.yaml | sed 's/.yaml//'); do for t in gd a0; do echo $n $t; done; done | xargs -P 3 -L1 bash -c 'one $0 $1'; echo done > all.done
