import sys; sys.argv=["x","zzz"]; exec(open("/tmp/claude-0/s/268865888708/scratchpad/parts.py").read())
def say(w,t):
    e=w.submit(t); print("  ",w.clock.tick,t,"->",e.kind,"|",e.text[:200])
for tail in ("come alongside","pull to the north"):
  for gap in (0,20):
    w=brig(); print("== gap",gap,"then",tail)
    say(w,"go to the launch"); w.run(10); say(w,"come alongside"); w.run(gap); say(w,"go to the launch"); w.run(200)
    print("   hulls",sorted(w.hulls),"| followed",w.followed,"| captain",w.people.captain.name,"in",w.people.captain.hull)
    say(w,tail); w.run(60); say(w,"come alongside"); w.run(300)
    print("   hulls",sorted(w.hulls),"| followed",w.followed,"| captain in",w.people.captain.hull)
