from lib import *
from tests.test_sail_keys_orders import KEYED,AT_QUARTERS,IN_THE_BOAT,FROM_THE_TABLE
W=['the sail on the starboard bow','a sail on the starboard bow','the ship on the starboard bow','a ship on the starboard bow','the frigate on the starboard bow','the sail to leeward','the ship to leeward','the stranger on the starboard bow','the sail','the ship','the sail bearing {p}','the ship bearing {p}, distant four cables','the frigate on the starboard bow, bearing {p}, distant four cables']
S3=[('enemy','frigate','france',33,0.33),('speck','corvette','britain',36,9.5),('far','corvette','britain',34,2.6)]
V={**KEYED,**{'engage':'engage {} to starboard','bear':'bear down on {}','glass':'put the glass on {}','signal':'make the signal to chase to {}','follow':'follow {}','speak':'speak {}'},**FROM_THE_TABLE}
base=None
for v,form in V.items():
    w=scene(S3); p=[i for i in w.readings['strangers']['items'] if i['id']=='enemy'][0]['bearing']
    if v=='engage':
        for o in('beat to quarters','clear for action'): w.submit(o)
        w.run(400)
    if v=='give chase': [print('   ',i['id'],i['words'][:90]) for i in w.readings['strangers']['items']]
    for ph in W:
        e=w.submit(form.format(ph.format(p=p))); d=str(e.data); t=e.text
        ids=[x for x in('enemy','speck','far') if f"'{x}'" in d or f'sail:{x}' in d]
        print(f'{v[:28]:28s} | {ph[:60]:60s} | {e.kind[:20]:20s} | {",".join(ids):8s} | {t[-150:] if e.kind=="order.rejected" else t[:110]}')
