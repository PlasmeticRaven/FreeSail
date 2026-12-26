cd $S/g3; one(){ bash $S/g3/run.sh $2 $S/g3/$1.yaml $S/g3/$1.$2 -- 7200 7200 7200 "the ground tackle" "the captain"; }; export -f one
for t in ge gc; do for n in $(ls b/*.yaml c/*.yaml $(sed 's/$/.yaml/' names) | sed 's/.yaml//'); do echo $n $t; done; done | xargs -P 3 -L1 bash -c 'one $0 $1'; echo done > batch2.done
