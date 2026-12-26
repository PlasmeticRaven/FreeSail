# ir1.sh TREE SCENE TICKS PATCH|-
K=/KIT/pace; mkdir -p $K/cg; export PYTHONHASHSEED=0; cd /home/user/$1; h=$(git rev-parse --short=8 HEAD); p=$4; [ "$p" = - ] && p=; f=$K/cg/$h-$2-$3-${4/-/plain}
out=$(timeout 900 valgrind --tool=callgrind --instr-atstart=no --collect-jumps=no --callgrind-out-file=$f.out python3.11 -B $K/ir.py $2 $3 $p 2>&1)
printf '%s %s %s %s %s %s\n' $h $2 $3 ${4/-/plain} "$(echo "$out" | sed -n 's/.*Collected : //p')" "$(echo "$out" | grep -E '^[0-9a-f]{12}$|Error')" >> $K/ir.txt; rm -f $f.out*
