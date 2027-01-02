exec(open(__import__('os').environ['S']+'/qy/q.py').read())
from freesail.core import replay as P; from freesail.api.session import ship_factory
F=Path(os.environ['S'])/'qy'
def on(g,x,back='come aboard',t=0):
    try:
        e=g.submit(back); g.run(3600); c=g.people.captain; s=g.__dict__.get('_own') or g.own; print('  ',x,'|',e.kind,e.text[:90],'| him',c.where,c.hull,'boats out',[k for k,h in g.hulls.items() if B.is_boat(h)],'log',g.log.digest()[:10])
    except Exception as ex: print('  ',x,'STOPPED',type(ex).__name__,str(ex)[:200])
def roads(f,x,back='come aboard',**k):
    import shutil
    for how in ('checkpoint','replay','until'):
        g_=F/f'{f.stem}-{how}.json'; shutil.copy(f,g_); cp=P.checkpoint_path(f)
        if how=='checkpoint' and cp.exists(): shutil.copy(cp,P.checkpoint_path(g_))
        try: g,r=P.load_report(g_,ship_factory,**({'until_tick':k.get('until',2200)} if how=='until' else {}))
        except Exception as ex: print('  ',how,'NOT LOADED',type(ex).__name__,str(ex)[:300]); continue
        print('  ',how,'->',r.how,getattr(r,'parted',None),[str(x)[:170] for x in (getattr(r,'lines',None) or getattr(r,'said',None) or [])][:4]); on(g,x+' '+how,back)
if M=='ashore':
    w,s,b,him=quay(); w.run(300); w.submit('go to the market'); w.run(60); f=F/'sa.json'; P.save_to_file(w,f); print('digest at save',w.log.digest()[:10],w.clock.tick); on(w,'on'); roads(f,'ashore',until=w.clock.tick-3700)
if M=='inher':
    w,s,b,him=quay(boat='jolly boat'); w.submit('go to the boat'); w.run(120); f=F/'sb.json'; P.save_to_file(w,f); on(w,'on','go ashore'); roads(f,'in her','go ashore')
if M=='mk': # on the trunk: a save with him in his boat at the quay; one on an errand by name; orders it refused and we take
    w,s,b,him=quay(go=False); w.submit('go ashore'); w.run(300); P.save_to_file(w,F/'t1.json'); print(him.where,w.clock.tick,w.log.digest()[:10])
    w=at_anchor_in(CARRICK_ROAD); w.submit('send the barge ashore'); print(w.submit('send the jolly boat ashore').text[:100]); w.submit('send the cutter ashore'); w.run(900); P.save_to_file(w,F/'t2.json'); print(w.dealings.boat.boat_name,w.log.digest()[:10])
if M=='open':
    for n,back in (('t1','go ashore'),('t2','sound the well')): print('## trunk save',n); roads(F/f'{n}.json',n,back)
