cd $(dirname $0)
printf "%s\n" frigate-36 brig cutter seventy-four merchant-xebec topsail-schooner | xargs -P4 -I{} sh -c 'timeout 1500 ../v311b/bin/python nf.py '$(dirname $PWD)'/b1 {} > nf-{}.txt 2>&1'
touch nf.done
