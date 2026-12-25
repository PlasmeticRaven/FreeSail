import sys; X=sys.argv[1:]; sys.argv=["x"]; exec(open("/tmp/claude-0/s/090418368502/scratchpad/p147/f352/berth.py").read().split("if __name__")[0])
from freesail.world import regimes; from freesail.world.tide import load_tide; from freesail.world.geo import Position
t=load_tide(); H="frigate-36 seventy-four three-decker".split(); F={h:regimes.figures_of_file(f"data/ships/{h}.yaml") for h in H}
def go(name,la,lo,a,b,reach,need="frigate-36"):
    print("==",name); p=Position(la,lo); got=[]
    for r in range(0,reach,20):
        n=max(1,int(2*math.pi*r/25))
        for k in range(n):
            q=dp(p,360*k/n,r) if r else p; d=c.depth_at(q)
            if d is None or not a*FM<=d<=b*FM or any(bd(q,g)[1]<120 for g in got) or not regimes.floats_on_her_circle(c,t,q,F[need]): continue
            got.append(q); show(q,f"{r} m {P(360*k/n)} "+" ".join(h for h in H if regimes.floats_on_her_circle(c,t,q,F[h])))
            if len(got)>4: return
go("lipari from the old mark",38.4710,14.9559,12,14.5,1500)
go("palma from the old mark",28.6820,-17.7610,16,20,1200)
go("scilla from the old mark",38.2535,15.7100,11.4,13.5,700)
