S=/scratch
R=repos/plasmeticraven/freesail
while true; do
  cur=$(
   for h in $(cat $S/watch.hashes); do
     f=$(git -C /home/user/FreeSail rev-parse $h 2>/dev/null)
     gh api "$R/commits/$f/check-runs?per_page=100" --jq '.check_runs[]|select(.status=="completed")|"'$h' \(.name): \(.conclusion)"' 2>/dev/null || true
   done
   for d in D312 D330 D313 R364 S330 m1_six A313b gate221 q364b mut364; do [ -e $S/$d.done ] && echo "$d done"; done
  )
  cur=$(printf '%s\n' "$cur" | sort -u)
  printf '%s\n' "$cur" | while read -r l; do [ -n "$l" ] && ! grep -qxF -- "$l" $S/watch4.seen 2>/dev/null && { echo "$l"; echo "$l" >> $S/watch4.seen; }; done
  sleep 45
done
