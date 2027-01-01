"""The captain orders a tack and, each time he is held, gives the order the hands name: how many times before she is away. astold.py PORTS LIE_MIN WAIT_MIN KNOTS"""
import sys,re; A=sys.argv[:]; sys.argv=['x','frigate-36','9',A[4],A[1],'18',A[2]]; exec(open(A[0].rsplit('/',1)[0]+'/sweep.py').read().split("for p in ports:")[0])
for p in ports:
    at=load_port(port_files()[p],R[p][1]).anchorage.position; c=pts[round(out(R[p][1],at)[1]/22.5)%16]
    for wind in range(0,360,45):
        for tack in ('starboard','larboard'):
            w=begin(p,float(wind)); order=f'get under way on the {tack} tack and steer {c}'; told=[]
            for n in range(6):
                q=sail(w,order,None,8)
                if not q['held']: break
                m=re.search(r"wind (.*?) on the (\w+) bow.*'(Get under way on the \w+ tack)'",q['held']); told.append((w.clock.tick//60,m.group(1)+' '+m.group(2)) if m else q['held'][:160]); order=(m.group(3).lower() if m else order)+f' and steer {c}'; y=[]
                for k in range(int(A[3])): w.run(60); y.append(round(rel(w)))
                told.append(y[::2])
            if told: print(f"{p} wind {wind} {tack}: held {sum(not isinstance(x,list) for x in told)} times, then {'away' if q['away'] else 'NOT AWAY'} {'AGROUND' if q['aground'] else ''}| {told}",flush=True)
