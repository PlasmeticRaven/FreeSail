"""The game's first ship founders, her captain the player: he is in her launch, aboard her, ashore, or aboard the Juno. What he is told, what he may do, the count, the game going on, and a save after. first-lost.py K DIR CASE"""
import sys; A=sys.argv[:]; sys.argv=[A[0],A[1],A[2],'none']; src=open(A[1]+'/boat-alone.py').read().split("def adrift()")[0]; exec(src)
from freesail.agents.harness import Harness; from freesail.agents.agent import SamplingPolicy, officer as officer_station; from freesail.agents.fake import Fake; from freesail.agents.model import Reply
CASE=A[3]; w,j=scene(alone=True,company=False); told=[]
def act(s,turns):
    told.append((w.clock.tick,s.get('reason') if isinstance(s,dict) else str(s)[:60],[x.get('text','')[:230] if isinstance(x,dict) else str(x)[:230] for x in (s.get('log') or [])][-3:] if isinstance(s,dict) else '',(s.get('notices') or '') if isinstance(s,dict) else '',str(s.get('you'))[:160] if isinstance(s,dict) else '')); return Reply(text='Aye.')
h=Harness(w.first_hull,officer_station(SamplingPolicy.in_lockstep(14400,'notable','urgent'),world=w,patience_s=10**7),Fake([act],loop=True)) if CASE!='noseat' else None
if h: h.start()
census(w,'start')
for k in range(900): w.world_order('aboard: a seam found working',source=knowledge.OWNER_SOURCE)
if CASE in('launch','noseat'): [say(w,o) for o in ('go to the launch','give way','steer east')]; w.run(360); say(w,'lie on your oars')
elif CASE=='juno': [say(w,o) for o in ('go to the launch','come alongside the Juno')]; w.run(500)
elif CASE=='ashore': say(w,'go ashore'); 
f=w.first_hull
for k in range(90):
    if f.ship.extra.get('foundered'): break
    w.run(60)
t=int(f.ship.extra.get('foundered') or 0); print('foundered',t,'|',at(w)); n0=len(told); w.run(60); news(w,t-1); census(w,'gone'); print('  ',at(w)); print('   hulls',list(w.hulls),'followed',w.followed)
print('   THE OFFICER:',[x for x in told if x[0]>=t][:5]); print('   released',h.agent.released if h else None)
for o in ('where am I','the people','the boat','the strangers','come alongside','pull for the ship','go to the cabin','set the topsails','save','the position','the squadron'): say(w,o)
for x in ('the ship','Juno','Raven'):
    try: print('   follow',x,w.follow(x).text[:160])
    except Exception as z: print('   follow',x,'REFUSED',type(z).__name__,str(z)[:200])
try: print('   back',w.follow('launch').text[:100])
except Exception as z: print('   follow launch',type(z).__name__,str(z)[:120])
if CASE!='ashore' and 'the ship:launch' in w.hulls: w.follow_him('the ship:launch') if hasattr(w,'follow_him') else None
save(w,'first-'+CASE)
if CASE in('launch','noseat'):
    for o in ('give way','come alongside the Juno'): say(w,o)
    for k in range(60):
        w.run(60)
        if str(bowen(w).hull)=='juno': break
    w.run(60); news(w,w.clock.tick-400,8); census(w,'aboard the Juno?'); print('  ',at(w),'followed',w.followed); [say(w,o) for o in ('where am I','the people','set the topsails','go to the boat')]; save(w,'first-aboard-'+CASE)
    print(W(w,f'command: a new command for Captain Bowen: the frigate "Juno" at Torbay').text[:200]); say(w,'take command of her'); w.run(60); print('  ',at(w)); [say(w,o) for o in ('weigh anchor','make sail','the people')]
e=None
for d in range(26):
    try: w.run(3600)
    except Exception as z: e=z; print('   THE GAME STOPPED',type(z).__name__,str(z)[:300]); import traceback; traceback.print_exc(); break
print('   a day on',w.clock.ship_time,'hulls',list(w.hulls)); census(w,'a day on'); save(w,'first-day-'+CASE,300); print('   the officer since',[x[:2] for x in told if x[0]>=t][-5:])
