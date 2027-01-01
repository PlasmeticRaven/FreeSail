"""A frigate at anchor in Carrick Road given to her rules captain, bound for Plymouth: wind E, ESE, SE, SSE, several seeds and hours. falmouth.py WINDS SEEDS HOURS [ship]"""
import sys; A=sys.argv[:]; sys.argv=['x','0']; src=open(A[0].rsplit('/',1)[0]+'/rules.py').read().split("for port,to in")[0]; exec(src)
for wind in map(float,A[1].split(',')):
    for hour in map(int,A[3].split(',')):
        for seed in map(int,A[2].split(',')):
            w=game('falmouth','plymouth',wind,hour,seed=seed,ship=A[4] if len(A)>4 else 'frigate-36'); x,y=w.ship_x,w.ship_y
            for k in range(200):
                w.run(30)
                if w.ground.aground: break
            un=next((e.tick//60 for e in w.log if e.kind=='ship.under_way'),None); print(f'wind {wind:.0f} hour {hour} seed {seed}: {"AGROUND" if w.ground.aground else "afloat "} at {w.clock.tick//60} min, {math.hypot(w.ship_x-x,w.ship_y-y)/1852:.1f} miles; under way at {un}',flush=True)
