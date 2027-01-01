import sys,os,json; S='SCRATCH'; t,ship,kn=sys.argv[1:4]; os.chdir(f'{S}/{t}'); sys.path.insert(0,os.getcwd())
from datetime import datetime
from tests.test_ports import world_at,events
R={}
for wd in (0,45,90,135,180,225,270,315):
    for h in (6,13):
        w=world_at({"lat_deg":50.06,"lon_deg":-5.0},heading=340.0,speed=1.0,ship=f'data/ships/{ship}.yaml',wind=float(wd),wind_kn=float(kn),start=datetime(1805,6,14,h,0),ports=['falmouth'])
        w.submit('set plain sail'); w.captain.set_intent('bound for Falmouth'); end=None; pulled=0; anc=0; left=0
        for k in range(600):
            w.run(60); s=w.ship.extra.get('sweeps'); on=bool(s and s.pulling); pulled+=on; anc+=on and w.at_anchor
            if events(w,'ship.aground'): end='AGROUND '+events(w,'ship.aground')[0].text[:110]; break
            if w.at_anchor and w.position.lat_deg>50.14: 
                left+=1
                if left>30: end='in the road'; break
        end=end or ('at anchor outside' if w.at_anchor else 'at sea'); s=w.ship.extra.get('sweeps')
        c=lambda x: sum(1 for e in w.log if x in e.text)
        print(t,ship,kn,wd,h,'|',end,k+1,'min',round(w.position.lat_deg,3),round(w.position.lon_deg,3),'pulled',pulled,'at anchor pulling',anc,'sweeps now',s and (s.out,s.manned,s.stroke),w.captain.state,'| out orders',sum(1 for e in w.log if e.text.startswith('Order') and 'give way' in e.text),'not hands',c('Not hands')+c('short-handed')+c('Only '),flush=True)
