# first.sh DIR NICE : the running pythons whose working directory is under DIR are given NICE (mine alone)
S=/tmp/claude-0/s/216819874483/scratchpad
for p in $(pgrep -f venv311/bin/python); do [ "$(readlink /proc/$p/cwd)" = "$S/$1" ] && renice -n $2 -p $p >/dev/null; done; echo done
