"""690. A ship foundered and kept: what her log, her deck and every page say from that second, each minute and after; the prompt's state. kept.py K DIR first|second aboard|ashore|boat look|stay [save]
aboard: he stays in her an hour, tries the deck's orders, then takes to the launch. ashore: her launch is away at the quay. boat: he has sent her boat to the Raven with a lieutenant."""
import sys,collections; A=sys.argv[:]; sys.argv=[A[0],A[1],A[2],'none']; src=open(A[1]+'/boat-alone.py').read().split("def adrift()")[0]; exec(src)
WHICH,CASE=A[3:5]; w,j=scene(alone=True,company=False)
if WHICH=='second':
    W(w,'command: a new command for Captain Bowen: the frigate "Juno" at Torbay',False); [say(w,o) for o in ('go to the launch','come alongside the Juno')]
    while str(bowen(w).hull)!='juno': w.run(30)
    say(w,'take command of her'); w.run(60)
f=w.hulls['juno'] if WHICH=='second' else w.first_hull; N=f.ship.name
for k in range(900): w.world_order('aboard: a seam found working',source=knowledge.OWNER_SOURCE)
say(w,'stand by: tell me at 3 bells') if 0 else None; say(w,'at 06:00 heave the log') if 0 else None; say(w,'standing order: at 05:30 sound the well')
while f.water.state is None or f.water.state.tons<150: w.run(20)
if CASE=='ashore': say(w,'go ashore')
if CASE=='boat': say(w,'send the boat to the Raven with Mr Pearce' if WHICH=='first' else 'send the boat to the Raven with Mr Gregory')
if 'look' in A: print('  ',w.follow('Raven').text)
while not f.ship.extra.get('foundered') and w.clock.tick<9000: w.run(1)
t=f.ship.extra['foundered']; PAGES=('the ship','who is aboard','the people','where am I','the well','the pumps','the watch','the anchor','the boat','the boats','the strangers','the lookout','the stations','the captain','the guns','the speed','the heading','the depth of water','the hands on deck','work in hand','the sail','the time','the bell','the officer of the watch','the stores'); last={}
def pages(tag):
    print(f'-- {tag} [{w.clock.tick}] {at(w)} | {N} in the world {f.id in w.hulls} gone {f.__dict__.get("gone_from_the_sea")} her boat {f.dealings.boat.away} {f.dealings.boat.phase}',flush=True); c=replay.trial_copy(w,raising=True)
    for p in PAGES:
        try: e=c.submit(p); x=f'{e.kind} | {e.text[:230]}'
        except Exception as z: x='STOPPED '+type(z).__name__+str(z)[:200]
        if last.get(p)!=x: print('    ',p,'->',x)
        last[p]=x
print('FOUNDERED',t); pages('that second'); w.run(60-w.clock.tick%60+5); pages('the next minute'); 
if 'save' in A: save(w,'kept',5400)
w.run(1500); pages('half an hour')
if CASE=='aboard' and 'look' not in A:
    for o in ('weigh anchor','set the topsails','fire a gun','sound the well','man the pumps','beat to quarters','hail the Raven','heave the log','go to the cabin','go on deck'): say(w,o)
w.run(2100); pages('an hour')
L=[e for e in f.log if e.tick>=t]; print('HER LOG SINCE',dict(collections.Counter(e.kind for e in L)))
for e in [e for e in L if e.kind not in('wind.gust','order.rejected','order.accepted')][:45]: print('    ',e.tick,e.severity.name,e.kind,'|',e.text[:190])
if CASE=='aboard':
    if 'look' in A: print('  ',w.follow(N).text)
    for o in ('go to the launch','give way','steer east'): say(w,o)
elif 'look' in A:
    try: print('  ',w.follow(N).text)
    except Exception as z: print('   follow REFUSED',z)
w.run(300); pages('after')
if 'save' in A: save(w,'kept-after',600)
print('ended well')
