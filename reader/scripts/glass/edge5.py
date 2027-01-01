from lib import *
from freesail.world.signals import vessel_locker
from freesail.combat.guns import battery_of
def setup(s,cols={},q=True):
    w=scene(s,settle=5,orders=('beat to quarters','clear for action') if q else ())
    for v,(n,a) in cols.items():
        c=vessel_locker(w.vessels.find(v)).colours; c.nation,c.adjective=n,a
    w.run(120); return w
def g(w,o,clear=False,n=300):
    e=w.submit(o); d=str(e.data); m=[v.id for v in w.vessels.vessels if f"'{v.id}'" in d or f'sail:{v.id}' in d]
    t=e.text.replace('Order not carried out','ONCO'); r=m[0] if m else ('ASKED' if ' sail answer' in t or 'may be meant' in t else 'refused'); print(f'   {o} -> {r} | {t[:n]}')
    if clear: battery_of(w.ship).target=''
def show(w):
    for i in w.readings['strangers']['items']: print('      ',i['id'],'|',i['words'][:120],'| judged',[round(s.judged_m/1852,2) for s in w.lookout.sightings if str(s.feature.modern)==i['id']])
m=sys.argv[1]
if m=='rank':
    w=setup([('a','frigate','france',33,.42),('b','frigate','france',35,.52),('c','frigate','france',30,.9),('friend','frigate','britain',31,.6)]); show(w)
    for x in('the nearer frigate','the nearest frigate','the second nearest frigate','the farther frigate','the nearest French frigate','the second French frigate','the third nearest French frigate','the nearer French frigate on the starboard bow','the farthest sail','the first','the second','the nearer of the two frigates'):
        g(w,f'engage {x} to starboard',True,230); g(w,f'lay her aboard: {x}',True,230)
    for o in('the glass on the nearer frigate','the glass on the second nearest frigate','make out the farthest frigate','take a bearing of the nearest frigate','give chase to the nearest French frigate','hail the nearest frigate: what ship?'): g(w,o,True,200)
if m=='neutral':
    w=setup([('dane','frigate','denmark',33,.4),('enemy','frigate','france',35,.5)]); show(w)
    for o in('engage the frigate to starboard','engage the nearer frigate to starboard','engage the Danish frigate to starboard','lay her aboard','lay her aboard: the nearer frigate','give chase to the frigate'): g(w,o,True,420)
    print('## the Dane alone'); w=setup([('dane','frigate','denmark',33,.4)]); 
    for o in('engage the frigate to starboard','engage her to starboard','lay her aboard','lay her aboard: the frigate','engage the sail on the starboard bow to starboard'): g(w,o,True,460)
    g(w,'engage the frigate to starboard'); w.run(600); print('      log',[e.text[:200] for e in w.log if 'guns' in e.kind or 'neutral' in e.text.lower() or 'not at war' in e.text][-4:])
    print('## our own colours alone'); w=setup([('ally','frigate','britain',33,.4)])
    for o in('engage the frigate to starboard','engage the British frigate to starboard','engage her to starboard','lay her aboard','lay her aboard: the frigate','give chase to the frigate','engage our consort the Ally to starboard'): g(w,o,True,420)
if m=='plain':
    print('## the guns laid on one that is now five miles off, a new enemy close'); w=setup([('old','frigate','france',33,.5)]); g(w,'engage the frigate to starboard'); 
    from freesail.world.geo import destination
    w2=w; v=w.vessels.find('old'); v.position=destination(w.position,math.degrees(w.ship.heading)+33,5*1852)
    w.vessels.serial+=1; n=vessel_from_spec(w,{"id":"new","description":"frigate","name":"New","nation":"france","position":destination(w.position,math.degrees(w.ship.heading)+40,.4*1852).to_dict(),"goal":"bound for 49 48 N 4 30 W"},w.vessels.serial); n.plan=[("lie_to",math.inf)]; w.vessels.add(n); w.run(130); show(w)
    for o in('lay her aboard','lay her aboard: the frigate','engage the frigate to starboard','lay her aboard: the nearer frigate','engage the nearer frigate to starboard'): print('   [mark',battery_of(w.ship).target,']',end=''); g(w,o,False,300)
    print('## chase in hand, no mark'); w=setup([('far','frigate','france',33,1.5),('near','frigate','france',-30,.4)]); g(w,'give chase to the farther frigate'); g(w,'lay her aboard'); 
    print('## none engaged, a friend near, the enemy beyond'); w=setup([('friend','frigate','britain',33,.3),('enemy','frigate','france',-30,.9)]); g(w,'lay her aboard'); g(w,'engage her to starboard')
    print('## two enemies alike'); w=setup([('a','frigate','france',33,.5),('b','frigate','france',34,.52)]); g(w,'lay her aboard',False,420); g(w,'lay her aboard: the nearer'); g(w,'lay her aboard: the nearer frigate')
    w.vessels.find('a').struck=True; print('   a struck'); g(w,'lay her aboard: the frigate'); g(w,'engage the frigate to starboard'); g(w,'lay her aboard'); w.vessels.find('b').struck=True; battery_of(w.ship).target=''; print('   both struck'); g(w,'lay her aboard: the frigate'); g(w,'lay her aboard'); g(w,'engage the frigate to starboard')
if m=='old':
    print('## the ship he was told of is gone from sight: her line'); 
    w=setup([('dark','frigate','britain',31,.55),('enemy','frigate','france',33,.2)],{'dark':('','')}); show(w)
    l=[i['words'].split(':')[0] for i in w.readings['strangers']['items'] if i['id']=='dark'][0]; g(w,f'engage {l} to starboard',True,400); g(w,f'lay her aboard: {l}',True)
    print('## false colours'); w=setup([('ruse','frigate','france',33,.45),('friend','frigate','britain',36,1.2)],{'ruse':('britain','British')}); show(w)
    for o in('engage the frigate to starboard','engage the French frigate to starboard','engage the British frigate to starboard','engage the nearer British frigate to starboard','lay her aboard'): g(w,o,True,420)
