from meas import *
from freesail.ui.painter import _about
for n in sys.argv[1:]:
    w=world(ship=n,pos=(37.0,-0.5),wind_speed_kn=16.,wind_from_deg=20.); 
    for o in ("set the topsails","set the courses","set the main sail","set the foresail"): w.submit(o)
    out=[]
    V={}
    for rel in (0,45,90,135,180,225,270,315): V[rel]=put(w,"frigate","britain",at(w,90+rel,1500),"patrolling off Cartagena within 5 miles",name="S%d"%rel)
    w.crewed_settings={"cap":12}; w.run(60)
    from freesail.api import sail_keys
    for rel,v in V.items():
        k=sail_keys.key_of(w,v.id); 
        from freesail.api import queries
        import freesail.agents.tools as T
        pic=ask(w,"",deck=True,focused_on=v.name if 0 else "sail:"+v.id)
        if isinstance(pic,str): pic=ask(w,"",deck=True,focused_on=v.id)
        if isinstance(pic,str): out.append((rel,pic)); continue
        p,req=pic; k=min(req['snapshot']['ships'],key=lambda x:abs((math.degrees(math.atan2(x['at'][1],x['at'][0]))-req['aim']['turn_deg']+180)%360-180))['key'] if req['snapshot']['ships'] else None; r1=without(req,k); r0=r1; a=draw(req); b=draw(r0); D=np.abs(a["img"][60:]-b["img"][60:]).max(2)>6
        out.append((len(req['snapshot']['ships']),rel,round(req["aim"]["turn_deg"]),int(D.sum()),a["record"]["gl"]["in_frame"]["shown"])); 
        if D.sum()<3000: save(a,"hid_%s_%d"%(n,rel))
    print(n,[o for o in out],flush=True)
