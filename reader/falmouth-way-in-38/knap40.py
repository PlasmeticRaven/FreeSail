import sys,os; S='SCRATCH'; os.chdir(S+'/pk'); sys.path.insert(0,os.getcwd())
import tests.test_ports as TP; from freesail.world.geo import bearing_and_distance,destination
import math
w=TP._track_world(); ch=w.chart
held={x[:2] for x in TP._TRACKS_THROUGH_A_DANGER}; out=[]
for pid,port in sorted(w.ports.ports.items()):
    for which in port.tracks:
        for a,b in TP._track_legs(port,which):
            g,d=bearing_and_distance(a,b); n=int(d/25)+1
            for k in range(n+1):
                p=destination(a,g,d*k/n); G=ch.danger_under(p,math.radians(g),43.0,4.6,0.0)
                if G is not None: out.append((pid,which,G.where if hasattr(G,'where') else '',str(G)[:140],(pid,which) in held)); break
seen=set()
for o in out:
    if (o[0],o[1]) not in seen: seen.add((o[0],o[1])); print(o)
