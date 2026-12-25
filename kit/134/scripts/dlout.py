import gzip,json,sys,collections
S="/scratch/dl/"
W=("captain.state","captain.intent","crew.promoted","crew.demoted","crew.asleep","squadron.","guns.fired","ship.struck","prize","ship.hull","hull.","casualt","lookout.sail_lost","chase","signal.ordered","colours.struck","guns.hit","shot","people.")
for k in sys.argv[1:]:
    a,b=[json.load(gzip.open(f"{S}{t}_{k}.gz")) for t in ("t5","w1")]
    for t,d in (("trunk",a),("cure",b)):
        for n in d["hulls"]:
            L=[e for e in d["hulls"][n] if e[0]>22000]; c=collections.Counter(e[1] for e in L if e[1].startswith(("guns.","squadron","prize","captain","crew.pro","crew.dem","crew.sl","crew.aw","chase","damage","hit","shot","ship.struck","wound","colours")))
            print("==",k,t,n,dict(c))
            for e in L:
                if e[1].startswith(("captain.state","captain.intent","crew.promoted","crew.demoted","squadron.","prize")) and "book" not in e[1]: print("   ",round(e[0]/3600,2),e[1],e[2][:140])
