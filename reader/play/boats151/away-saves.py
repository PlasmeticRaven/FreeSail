"""The saves of the looked-away scene on his second ship, step by step: after each step a save, opened by transcript and acts and set beside the game. away-saves.py K DIR first|second"""
import sys; A=sys.argv[:]; sys.argv=[A[0],A[1],A[2],'none']; src=open(A[1]+'/boat-alone.py').read().split("def adrift()")[0]; exec(src)
CASE=A[3]; w,j=scene(alone=True,company=False)
if CASE=='second':
    W(w,'command: a new command for Captain Bowen: the frigate "Juno" at Torbay'); [say(w,o) for o in ('go to the launch','come alongside the Juno')]
    while str(bowen(w).hull)!='juno': w.run(30)
    say(w,'take command of her'); w.run(60)
for k in range(900): w.world_order('aboard: a seam found working',source=knowledge.OWNER_SOURCE)
f=w.hulls['juno'] if CASE=='second' else w.first_hull; n=f.ship.name; o='Amazon' if CASE=='second' else 'Juno'
while not f.ship.extra.get('foundered'): w.run(60)
w.run(60); L=lambda x:{k:[(e.tick,e.kind,e.text) for e in h.log] for k,h in x.hulls.items()}
def step(i,what,end=False):
    q=O/f'{CASE}-{i}.json'; replay.save_and_say(w,q); me=(w.followed,list(w.hulls),bowen(w).hull,bowen(w).where)
    for r in (('checkpoint',replay.BY_TRANSCRIPT,replay.BY_ACTS)):
        x=replay.load_report(q,ship_factory)[0] if r=='checkpoint' else replay.replay(json.load(open(q)),ship_factory,road=r); hx=(x.followed,list(x.hulls),bowen(x).hull,bowen(x).where); a,b=L(x),L(w); d=[(k,next((p for p in zip(a.get(k,[]),b[k]) if p[0]!=p[1]),('length',len(a.get(k,[])),len(b[k])))) for k in b if a.get(k)!=b[k]]
        print('  ',i,what,'|',r,'SAME' if hx==me and not d else f'DIFFERS {hx} for {me} {str(d)[:700]}',flush=True)
def fol(x): print('   follow',x,w.follow(x).text)
fol('Raven'); w.run(180); step(1,'looked at the Raven'); fol(n); w.run(60); step(2,'back'); say(w,'go to the launch'); w.run(1); step(3,'in her launch'); w.run(59); step(4,'a minute in her launch')
fol('the ship') if CASE=='second' else None; w.run(60); step(5,'after follow the ship'); fol(o); w.run(60); step(6,'looked at the other'); w.run(600); step(7,'ten minutes on'); print('ended well')
