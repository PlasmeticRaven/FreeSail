"""The captain's ship founders: every page from the minute before until she is gone and after; her own log since; what of her own work goes on. pages.py K DIR first|second launch|ashore|aboard|other|prize [consort]"""
import sys; A=sys.argv[:]; sys.argv=[A[0],A[1],A[2],'none']; src=open(A[1]+'/boat-alone.py').read().split("def adrift()")[0]; exec(src)
WHICH,CASE=A[3:5]; CON='consort' in A; w,j=scene(alone=True,company=False,nation='france' if CASE=='prize' else 'britain')
if CON: W(w,'ship "Raven": under the orders of the ship')
if CASE=='prize': W(w,'ship "Juno": a prize of the Amazon'); w.run(120)
def go(n,hid):
    for o in ('go to the launch',f'come alongside the {n}'): say(w,o)
    for k in range(60):
        if str(bowen(w).hull)==hid: return
        w.run(30)
if WHICH=='second':
    W(w,'command: a new command for Captain Bowen: the frigate "Juno" at Torbay'); go('Juno','juno'); say(w,'take command of her'); w.run(60)
    if CON: W(w,'ship "Raven": under the orders of the ship "Juno"')
f=w.hulls['juno'] if WHICH=='second' else w.first_hull; N=f.ship.name; O2='Amazon' if WHICH=='second' else 'Juno'
if CASE in('other','prize'): go(O2,'the ship' if WHICH=='second' else 'juno')
if CASE=='ashore': say(w,'go ashore'); w.run(1500 if 'landed' in A else 0)
for k in range(900): 
    with w.as_hull(f): w.world_order('aboard: a seam found working',source=knowledge.OWNER_SOURCE)
if CASE=='launch': [say(w,o) for o in ('go to the launch','give way','steer east')]; w.run(200); say(w,'lie on your oars')
PAGES=('the ship','where am I','the people','the well','the pumps','the watch','the sail set','the anchor','the boat','the boats','the strangers','the squadron','the prizes','the stations','the captain','the guns','the heading','the position','the speed','the depth of water','the land','the stores','the manifest','the lookout','the officer of the watch','work in hand','the hands on deck','keeping','the war','the news'); last={}
def pages(tag):
    print(f'-- {tag} [{w.clock.tick}] {at(w)} | hulls {list(w.hulls)} gone {f.__dict__.get("gone_from_the_sea")} done {f.vessel.done if f.vessel else None}',flush=True); c=replay.trial_copy(w,raising=True)
    for p in PAGES:
        try: e=c.submit(p); t=f'{e.kind} | {e.text[:260]}'
        except Exception as z: t='STOPPED '+type(z).__name__+str(z)[:200]
        if last.get(p)!=t: print('    ',p,'->',t)
        last[p]=t
t0=w.clock.tick
while not f.ship.extra.get('foundered') and w.clock.tick-t0<9000: w.run(20)
t=int(f.ship.extra.get('foundered') or 0); print('FOUNDERED',t); pages('as she founders'); gone=None
for k in range(1,16):
    w.run(60); g=f.__dict__.get('gone_from_the_sea') or f.id not in w.hulls
    if k in(1,2,5) or (g and not gone): pages(f'{k} minutes'+(' GONE' if g else ''))
    gone=gone or g
for o in ('come aboard',f'come alongside the {N}','come alongside',f'hail the {N}',f'pull for the {N}','set the topsails','go to the cabin',f'send the boat to the {N}'): say(w,o)
save(w,f'pages-{WHICH}-{CASE}',300)
w.run(1800); pages('three quarters of an hour'); w.run(7200); pages('nearly three hours'); census(w,'end')
print('HER OWN LOG SINCE',t); import collections; L=[e for e in f.log if e.tick>=t]; print('  ',collections.Counter(e.kind for e in L)); [print('    ',e.tick,e.severity.name,e.kind,'|',e.text[:200]) for e in L[:45]]
for h in w.hulls.values():
    if h is not f: print('TOLD IN',h.id,h.ship.name); [print('    ',e.tick,e.severity.name,e.kind,'|',e.text[:200]) for e in h.log if e.tick>=t and (N in e.text or 'gone down' in e.text)][:12]
print('ended well')
