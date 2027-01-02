cd $(dirname $0)/..; while ! [ -e jn54/a.done ]; do sleep 5; done
(for o in 0 1; do for r in "" put_her_about heave_to let_go_the_best_bower steer_SE_by_S steer_SW; do echo "gm falmouth:337.5:$o:3:Ushant:$r falmouth:337.5:$o:4:Ushant:$r falmouth:337.5:$o:5.5:Ushant:$r falmouth:0:$o:5.5:Plymouth:$r"; done; done) | xargs -P2 -I{} sh -c "timeout 3400 v311b/bin/python jn54/out54.py {} >> jn54/react.txt 2>&1"
timeout 900 v311b/bin/python jn54/out54.py gm falmouth:337.5:0:4:Ushant falmouth:0:0:5.5:Plymouth -v > jn54/v-gm.txt 2>&1
timeout 900 v311b/bin/python jn54/out54.py b0 falmouth:337.5:0:4:Ushant falmouth:0:0:5.5:Plymouth -v > jn54/v-b0.txt 2>&1
touch jn54/b.done
