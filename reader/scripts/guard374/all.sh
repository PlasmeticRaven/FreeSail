cd $S/g3; ls *-*.yaml | sed 's/.yaml//' > names
one(){ bash $S/g3/run.sh $2 $1.yaml $S/g3/$1.$2 -- 7200 7200 7200 "the ground tackle" "the sails" "the captain" "the position" "heave the lead" 300; }
export -f one
for t in gd a0; do for n in $(cat names); do echo $n $t; done; done | xargs -P 4 -L1 bash -c 'one $0 $1'
echo done > all.done
