from lib import *
from freesail.world.signals import vessel_locker
from freesail.combat.guns import battery_of
def setup(s,cols={}):
    w=scene(s,settle=5,orders=('beat to quarters','clear for action'))
    for v,(n,a) in cols.items():
        c=vessel_locker(w.vessels.find(v)).colours; c.nation,c.adjective=n,a
    w.run(120); return w
def g(w,o):
    e=w.submit(o); d=str(e.data); m=[v.id for v in w.vessels.vessels if f"'{v.id}'" in d or f'sail:{v.id}' in d]
    r=m[0] if m else ('ASKED' if 'sail answer' in e.text else 'refused')
    print(f'   {o} -> {r} | {e.text[:420]}'); return r
def show(w): 
    for i in w.readings['strangers']['items']: print('      ',i['id'],'|',i['words'][:170],'| judged',[round(s.judged_m/1852,2) for s in w.lookout.sightings if str(s.feature.modern)==i['id']])
V=('engage {} to starboard','lay her aboard: {}')
mode=sys.argv[1]
if mode=='twice':
    for near,far in(('france','britain'),('britain','france'),('france','france')):
        for r in(1.5,1.9,2.1,2.6,7):
            w=setup([('near','frigate',near,33,.45),('far','frigate',far,35,.45*r)]); j={str(s.feature.modern):s.judged_m for s in w.lookout.sightings}
            print(f'## near {near}, far {far}, true {r}, judged {j["far"]/j["near"]:.2f}:',end=' ')
            out=[]
            for f in V:
                e=w.submit(f.format('the frigate on the starboard bow')); d=str(e.data); out.append('ASKED' if 'sail answer' in e.text else next((x for x in('near','far') if f"'{x}'" in d or f'sail:{x}' in d),'refused'))
            print(out)
if mode=='false':
    print('## an enemy under British colours, a true friend beside her, another French'); w=setup([('ruse','frigate','france',33,.45),('friend','frigate','britain',36,.55),('enemy','frigate','france',30,.7)],{'ruse':('britain','British')}); show(w)
    for f in V:
        for x in('the frigate on the starboard bow','the British frigate','the French frigate'): g(w,f.format(x))
    print('## the ruse and the friend alone'); w=setup([('ruse','frigate','france',33,.45),('friend','frigate','britain',36,1.2)],{'ruse':('britain','British')}); show(w)
    for f in V:
        for x in('the frigate on the starboard bow','the French frigate','the British frigate'): g(w,f.format(x))
    g(w,'engage her to starboard')
    print('## she hoists her own'); c=vessel_locker(w.vessels.find('ruse')).colours; c.nation,c.adjective='france','French'; w.run(120); show(w)
    for f in V:
        for x in('the frigate on the starboard bow','the British frigate','the French frigate'): g(w,f.format(x))
if mode=='unknown':
    print('## the limit: the enemy has closed; her old line fits a second of no colours'); w=setup([('enemy','frigate','france',33,.2),('dark','frigate','britain',31,.55)],{'dark':('','')}); show(w)
    l=[i['words'].split(':')[0] for i in w.readings['strangers']['items'] if i['id']=='dark'][0]
    for f in V: g(w,f.format(l))
    print('## the same, she too far for colours'); w=setup([('enemy','frigate','france',33,1.5),('dark','frigate','britain',31,5.0)]); show(w)
    l=[i['words'].split(':')[0] for i in w.readings['strangers']['items'] if i['id']=='dark'][0]
    for f in V: g(w,f.format(l))
    print('## a speck beyond'); w=setup([('enemy','frigate','france',33,.4),('speck','frigate','britain',35,9.5)]); show(w)
    for x in('the sail on the starboard bow','the ship','the frigate','a sail'):
        for f in V: g(w,f.format(x))
    print('## a friend near, a speck'); w=setup([('friend','frigate','britain',33,.4),('speck','frigate','france',35,9.5)]); show(w)
    for x in('the sail on the starboard bow','the frigate'):
        for f in V: g(w,f.format(x))
if mode=='other':
    print('## the orders not touched'); w=setup([('enemy','frigate','france',33,.45),('friend','frigate','britain',31,.43)]); show(w)
    for o in('engage her to starboard','lay her aboard','grapple her','boarders away','lay her aboard: her','lay her aboard: the enemy','engage the enemy to starboard','engage the nearest to starboard','lay her aboard: the chase','hail the frigate: what ship?','the glass on the frigate','make out the frigate','take a bearing of the frigate','give chase to the frigate','give chase','send the boat to the frigate','ease the chase','fire at the frigate','keep station on the frigate','when the frigate bears abeam: engage the frigate to starboard'): g(w,o)
