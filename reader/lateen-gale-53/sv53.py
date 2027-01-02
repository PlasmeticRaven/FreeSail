# sv53.py TREE: a xebec saved in the midst of every road of shifting, by checkpoint and by orders, sailed on an hour beside the play
# sv53.py TREE PLAY / READ: trunk games with a shift in hand, opened on another tree
import sys,os,json,math; S='SCRATCH'; t=sys.argv[1]; mode=sys.argv[2] if len(sys.argv)>2 else ''; os.chdir(f'{S}/{t}'); sys.path.insert(0,os.getcwd())
from freesail import units
from freesail.api.session import make_world,ship_factory; from freesail.core.world import Scenario; from freesail.core import replay
def begun(ship,kn,course):
    w=make_world(7,f'data/ships/{ship}.yaml',Scenario(wind_from_deg=0.0,wind_speed_kn=kn,gustiness=0.3,ship_heading_deg=90.0,ship_speed_kn=4.0))
    w.submit('set plain sail'); w.run(900); w.submit(course); w.run(300); return w
R={'shorten once':['shorten sail'],'shorten twice':['shorten sail',300,'shorten sail'],'shift the suit':['shift the lateens for the small lateens'],'storm canvas':['set the storm canvas'],
 'plain sail back':['set the storm canvas',4500,'set plain sail'],'plain sail called off':['shorten sail',300,'shorten sail',500,'set plain sail',400,'shorten sail'],'foresail alone':['shift the foresail for the small foresail'],'taken in as it waits':['shift the lateens for the small lateens',200,'take in the foresail','take in the mizen']}
if mode in('PLAY','READ'): R={k:v for k,v in R.items() if k in('foresail alone',)}|{'main':['shift the mainsail for the small mainsail'],'three':['shift the mainsail for the small mainsail','shift the foresail for the small foresail','shift the mizen for the small mizen']}
def st(w): return [[i.evo.id,i.subject_id,i.waiting,getattr(i.script,'plan',None) and i.script.plan[i.script.index] if i.script is not None and getattr(i.script,'plan',None) else None] for i in w.ship.extra['evolutions'].instances if i.evo.id=='shift_sail']
def face(w): d=w.ship.dyn; return [w.log.digest(),repr(d.u),repr(d.heading),repr(d.heel),sorted((s.id,str(s.state),round(s.sheet_angle,12),s.lug_side) for s in w.ship.sails.values())]
n=bad=0
for ship in ('xebec','merchant-xebec'):
  for name,seq in R.items():
    for course in ('steer full and by','steer 75'):
      for dt in ((20,150,420,800,1150) if not mode else (60,500)):
        f=f'{S}/lg53/sv-{"x" if mode else t}-{ship[:3]}-{name.replace(" ","_")}-{course[-2:]}-{dt}.json'
        if mode!='READ':
            w=begun(ship,30.0,course)
            for o in seq: w.run(o) if isinstance(o,int) else w.submit(o)
            w.run(dt); s=st(w); replay.save_to_file(w,f); f0=face(w); w.run(3600); f1=face(w)
            if mode=='PLAY': print(t,ship,name,course,dt,s,'%.1f'%(w.ship.dyn.u*1.944),flush=True); continue
            d=json.load(open(f)); d['build']={'name':'another','rules':'x'}; d['builds']=[d['build']]; g=f[:-5]+'-acts.json'; json.dump(d,open(g,'w'))
            for h in (f,g):
                x,r=replay.load_report(h,ship_factory); a=face(x)==f0; sx=st(x)==s; x.run(3600); b=face(x)==f1; n+=1
                if not(a and b and sx): bad+=1; print('BAD',t,ship,name,course,dt,r.how,s,a,sx,b,[y[:200] for y in r.words],flush=True)
            os.remove(f); os.remove(g)
        else:
            x,r=replay.load_report(f,ship_factory); k=len(x.log); s=st(x); lo=99
            for _ in range(3600): x.run(1); lo=min(lo,x.ship.dyn.u*1.944)
            e=[y.text[:90] for y in list(x.log)[k:] if 'Set the' in y.text or 'fail' in y.kind or 'could not' in y.text.lower()]
            o=x.submit('shorten sail'); x.run(1800); print(t,ship,name,course,dt,r.how,s,'lo %.1f u %.1f'%(lo,x.ship.dyn.u*1.944),e[:6],'|',o.text[:110],'|',st(x),[z.id for z in x.ship.sails.values() if z.is_set],flush=True)
  if not mode: print(t,ship,'loads',n,'bad',bad,flush=True)
