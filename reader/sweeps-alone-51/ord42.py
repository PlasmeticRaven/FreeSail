import sys,os,math; S='SCRATCH'; os.chdir(S+'/b1'); sys.path.insert(0,os.getcwd())
from datetime import datetime
from tests.test_ports import world_at
ST=datetime(1805,6,14,10,0)
def show(w,n,tag):
    s=w.ship.extra.get('sweeps'); print('##',tag,'u %.2f'%(w.ship.dyn.u*1.944),'anchor',w.at_anchor,'sweeps',s and (s.out,s.manned,s.stroke,round(s.hours,1)),'pos',round(w.position.lat_deg,4),round(w.position.lon_deg,4))
    for e in list(w.log)[n:]:
        if e.severity!='routine' or 'weep' in e.text or 'reject' in e.kind: print('    ',e.tick,e.kind,e.text[:230])
def g(tag,pre,seq,ship='brig',where={"lat_deg":50.1631,"lon_deg":-5.0345},kn=1.0,after=900,wind=0.0):
    try:
        w=world_at(where,ship=f'data/ships/{ship}.yaml',heading=0.0,wind=wind,start=ST,wind_kn=kn); 
        for o,t in pre: w.submit(o); w.run(t)
        n=len(w.log)
        for o,t in seq: print('  >',o,'|',w.submit(o).text[:200]); w.run(t)
        w.run(after); show(w,n,tag)
    except Exception as e: import traceback; print('ERR',tag); traceback.print_exc()
P=[('sweep her',900)]
g('anchor while pulling',P,[('let go the best bower',600)])
g('sweep at anchor',[('let go the best bower',600)],[('sweep her',600)])
g('weigh then',[('let go the best bower',600)],[('get under way',1800),('sweep her',600)],after=1200)
g('heave to while pulling',[('set plain sail',900)]+P,[('heave to',600)],kn=6)
g('tack while pulling',[('set plain sail',900)]+P,[('tack ship',900)],kn=7)
g('wear ship no wind',P,[('wear ship',900)],kn=0)
g('steer about in calm',P,[('steer south',900)],kn=0)
g('all sail set at sweeps',P,[('set plain sail',900)],kn=2)
g('beat to quarters and fire',P,[('beat to quarters',300),('fire the larboard broadside',300),('secure the guns',300),('man the sweeps',300)],kn=0)
g('outrun',[('set plain sail',1200)],[('sweep her',900)],kn=14,wind=120)
g('breeze grows 12 kn, reef',[('set plain sail',300)]+P,[('reef topsails',900),('in sweeps',300)],kn=10,wind=90)
g('boat and sweeps',P,[('send a boat to sound',300),('hoist out the launch',900)],kn=0)
g('pump',P,[('man the pumps',300)],kn=0)
g('drive ashore at sweeps',P,[('steer west',3600)],kn=0)
g('xebec fish/others',P,[('stop her',300),('pipe down',300),('give way',300),('call all hands',300)],ship='xebec',kn=0)
