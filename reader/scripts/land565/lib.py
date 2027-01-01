import sys,os,math; sys.path.insert(0,os.getcwd())
from datetime import datetime
from freesail.world.geo import Position,destination,bearing_and_distance
from freesail.world.ships import vessel_from_spec
from tests.test_known_truths import _sea_at
from freesail.combat.guns import battery_of
from freesail.world.signals import vessel_locker
HID=Position(49.97,-5.17)
def scene(ships,quarters=True):
    w=_sea_at(49.97,-5.24,'data/ships/frigate-36.yaml',datetime(1805,6,12,10,0),climatology=True); w.submit('heave to')
    if quarters: w.submit('beat to quarters'); w.submit('clear for action'); w.run(600)
    P={}
    for n,(desc,nat,lat,lon) in ships.items():
        w.vessels.serial+=1; v=vessel_from_spec(w,{'description':desc,'name':n,'nation':nat,'position':Position(lat,lon),'goal':'bound for Falmouth'},w.vessels.serial); v.plan=[('lie_to',math.inf)]; P[n]=w.vessels.add(v) or v
    return w,P
def hide(w,v,where=HID): v.position=where
def g(w,o,clear=True,n=330):
    e=w.submit(o); d=str(e.data); m=[v.name for v in w.vessels.vessels if f"'{v.id}'" in d or f'sail:{v.id}' in d]
    print(f'   {o} -> {m[0] if m else ("ASKED" if " answer to" in e.text or "may be meant" in e.text else "refused")} | {e.text.replace("Order not carried out","ONCO")[:n]}')
    if clear: battery_of(w.ship).target=''; w.submit('belay the boarders')
def show(w): print('     list:',[i['words'][:110] for i in w.readings['strangers']['items']],'| behind:',w.lookout.shut_in_words(w) if hasattr(w.lookout,'shut_in_words') else '')
