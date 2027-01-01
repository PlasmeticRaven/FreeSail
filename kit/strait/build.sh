# build.sh: the depth build without the ground, the ground derived, the build with it. cwd = the tree
S=/KIT/p147; P=$S/../venv311/bin/python; export PYTHONPATH=$PWD
B() { $P tools/build_charts.py --region strait --reuse-world --skip-fetch --cache $S/../src-cache $1 > $S/strait/build1.log 2>&1 || { tail -5 $S/strait/build1.log; exit 1; }; }
B --no-ground; $P tools/marks_ground.py --region strait --cache $S/../dem-cache 2>&1 | tail -8; B; grep "marks' ground" $S/strait/build1.log
