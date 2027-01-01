from w import *
def one(port,frm,hour,kind='frigate',kn=15,hrs=3.5,tag='',seed=7,gust=0.0,cap2=None,**kw):
    t=time.time(); w=make(port,frm,kn,hour,[(kind,'Sirene',f'bound for {port.title()}')],seed=seed,gust=gust,**kw); run(w,'Sirene',hrs); v,h=hull(w,'Sirene')
    if h is None: print('RES',json.dumps(dict(port=port,frm=frm,hour=hour,kind=kind,end='gone '+str(v.goal)))); return
    L=list(h.log); rd=None; c=h.captain
    try: rd=round(bearing_and_distance(h.position,c._port_of(c.intent.destination).outer_road.position)[1]/1852,2)
    except Exception:
        try:
            r=c._port_of(port).outer_road; rd=round(bearing_and_distance(h.position,Position(r.lat_deg,r.lon_deg))[1]/1852,2)
        except Exception as e: rd=type(e).__name__
    k=lambda *ks:[e.tick for e in L if e.kind in ks]
    def gap(x): x=[0]+x+[L[-1].tick]; return max(b-a for a,b in zip(x,x[1:]))//60
    g=[e for e in L if re.search(r'ground|touch|strand',e.kind)]
    err=None
    try: err=round(bearing_and_distance(h.position,h.reckoning.position)[1]/1852,2)
    except Exception: pass
    print('RES',json.dumps(dict(port=port,frm=frm,hour=hour,kind=kind,bear=len(k('bearing.taken')),fix=len(k('reckoning.fix')),gapfix=gap(k('reckoning.fix')),lead=len(k('sounding','lead.cast')),gaplead=gap(k('sounding','lead.cast')),trim=len([e for e in L if "trim the sheets" in str(e.actor) or e.kind=='sail.trimmed']),shorten=len([e for e in L if 'shorten' in e.text or 'take in' in e.text.lower() or 'taking in' in e.text]),legs=len([e for e in L if 'shaping a course' in e.text]),state=c.state,anchor=bool(h.at_anchor),atick=(k('ship.anchored') or [None])[0],road=rd,ground=[(e.tick,e.text[:80]) for e in g][:2],err=err,t=w.clock.tick,sec=round(time.time()-t)))); sys.stdout.flush()
    return w
if __name__=='__main__':
    n,m=int(sys.argv[1]),int(sys.argv[2]); J=[]
    for h in(3,9,15,21):
        for f in(180,225,270,315): J.append(('brest',f,h))
    for h in(6,14):
        for f in(180,225,270,90): J+= [('plymouth',f,h),('falmouth',f,h)]
    for i,j in enumerate(J):
        if i%m==n: 
            try: one(*j)
            except Exception as e: print('ERR',j,type(e).__name__,str(e)[:200])
