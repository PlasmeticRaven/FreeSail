R=PlasmeticRaven/FreeSail
for i in $(seq 1 230); do for r in "$@"; do B=$(gh api "repos/$R/actions/runs/$r/jobs?per_page=100" --jq '.jobs[]|[.name,.status,.conclusion]|@tsv' 2>/dev/null)
if echo "$B" | grep -q "failure\|timed_out\|cancelled"; then echo "$r NOT GREEN $(date -u)"; echo "$B"; exit; fi
if [ -n "$B" ] && ! echo "$B" | grep -qv completed; then echo "$r ALL DONE $(date -u)"; echo "$B"; exit; fi; done; sleep 30; done; echo "still waiting $(date -u)"
