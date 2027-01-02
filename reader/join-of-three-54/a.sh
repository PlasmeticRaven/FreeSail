cd $(dirname $0)/..; xargs -P2 -I{} sh -c "timeout 3400 v311b/bin/python jn54/out54.py {} >> jn54/out.txt 2>&1" < jn54/jobs; touch jn54/a.done
