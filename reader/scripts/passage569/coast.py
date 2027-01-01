from batch import *
import batch
# (3) merchants and cutters on passage along a coast for six hours; (2) a consort ordered into port ahead of us
def coast(kind,name,frm,nation,a,port,hrs=6,kn=14,hour=8):
    t=time.time(); w=make('falmouth',frm,kn,hour,[(kind,name,f'bound for {port}')],at=a,you=(a[0]-.06,a[1]),nation=nation); run(w,name,hrs,stop=False); v,h=hull(w,name); out(w,name,f'{kind} {a}->{port} wind {frm}',t); return w
def out(w,name,title,t):
    v,h=hull(w,name)
    if h is None: print('##',title,'no hull',v.goal,v.done); return
    L=list(h.log); by=collections.Counter()
    for e in L:
        m=re.match(r"standing order '(.+)'",str(e.actor)); 
        if m: by[m.group(1)]+=1
    ev=collections.Counter(e.kind for e in L if e.kind in('bearing.taken','reckoning.fix','sounding','log.read','helm.order','ship.tacked','ship.wore','ship.anchored','sail.trimmed','captain.state','sight.taken','reckoning.sight'))
    last={k:max([e.tick for e in L if k in str(e.actor)],default=None) for k in by}
    print('##',title,'|',h.captain.state,'| at',round(h.position.lat_deg,3),round(h.position.lon_deg,3),'|',dict(ev)); print('    by order',dict(by)); print('    last',last); print('    rules due',{r.name:(r.next_due_tick-w.clock.tick) for r in h.standing.book.rules if r.next_due_tick is not None} if hasattr(h,'standing') else '', '| ground',[e.text[:70] for e in L if 'ground' in e.kind][:1],'sec',round(time.time()-t)); sys.stdout.flush()
if __name__=='__main__':
    C6=[('merchant brig','Nancy',270,'britain',(49.95,-5.0),'Plymouth'),('merchant brig','Nancy',90,'britain',(50.15,-4.3),'Falmouth'),('cutter','Sprite',315,'britain',(49.9,-5.3),'Plymouth'),('cutter','Sprite',225,'britain',(50.1,-4.4),'Falmouth'),('merchant brig','Nancy',200,'britain',(49.6,-5.2),'Plymouth'),('cutter','Sprite',90,'britain',(50.2,-4.0),'Falmouth')]
    for c in C6[int(sys.argv[1])::int(sys.argv[2])]:
        try: coast(*c)
        except Exception as e: print('ERR',c,type(e).__name__,str(e)[:200]); sys.stdout.flush()
