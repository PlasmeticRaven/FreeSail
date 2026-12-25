import sys
P={ # name:(file,old,new)
"record never governs":("freesail/core/left_out.py","    moves, tick = (d.get(PLAYED) or {}).get(\"his_moves\"), int(world.clock.tick)\n    if moves is None:\n","    moves, tick = (d.get(PLAYED) or {}).get(\"his_moves\"), int(world.clock.tick)\n    if True:\n"),
"an older save not told apart":("freesail/core/left_out.py","    if moves is None:\n        return  # a save from before it\n","    moves = moves or []\n"),
"the boat called a ship who is there":("freesail/core/replay.py","            else:  # (a boat of his own the most often: carried fault 279)\n","            if hull is None and False:\n"),
"her absence not said":("freesail/core/replay.py","    for f in [f for f in noted if f[\"why\"] in (left_out.NOT_THERE, left_out.LOST)]:\n","    for f in [f for f in noted if f[\"why\"] in (left_out.LOST,)]:\n"),
}
n=sys.argv[1]
if n=="list": print("\n".join(P)); raise SystemExit
f,a,b=P[n]; t=open(f).read(); assert t.count(a)==1,(n,t.count(a)); open(f,"w").write(t.replace(a,b))
