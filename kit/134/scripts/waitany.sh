# waitany.sh MARK... : ends as soon as one of the marks is there; a mark run:ID is a run of the cloud that has ended
S=/tmp/claude-0/s/216819874483/scratchpad; n=0
while :; do for m in "$@"; do case $m in run:*) [ $((n % 6)) = 0 ] && case "$(gh api repos/plasmeticraven/freesail/actions/runs/${m#run:} --jq .status 2>/dev/null)" in completed) echo "$m ended"; date -u; exit;; esac;; *) [ -e $S/$m ] && { echo "$m"; date -u; exit; };; esac; done; n=$((n+1)); sleep 10; done
