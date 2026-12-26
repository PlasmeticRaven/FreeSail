S=/KIT; cd /home/user/${TREE:-wt-352m}; IFS='|' read -r s a b <<< "$1"; args=(); [ -n "$a" ] && args+=("$a"); [ -n "$b" ] && args+=("$b")
printf '%s # %s %s\n' "$(python3.11 -B $S/std/sail.py ${SC:-dispatches-falmouth} $s ${H:-1.5} "${args[@]}" 2>&1 | tail -4 | tr '\n' ' ')" "$a" "$b"
