import sys,os,math; sys.path.insert(0,os.getcwd())
from tests.test_sail_by_name import sails_about,_id_of
from freesail.world.ships import vessel_from_spec
from freesail.world.geo import destination
def scene(sails,hour=11,settle=120,orders=()):
    """sails: (id, description, nation, degrees from our head, miles[, name])"""
    w=sails_about((),hour=hour,settle_s=60)
    for o in orders: w.submit(o)
    if orders: w.run(900)
    w.run(59-w.clock.tick%60); head=math.degrees(w.ship.heading)
    for s in sails:
        vid,desc,nat,off,nm=s[:5]; w.vessels.serial+=1
        v=vessel_from_spec(w,{"id":vid,"description":desc,"name":s[5] if len(s)>5 else vid.title(),"nation":nat,"position":destination(w.position,head+off,nm*1852.0).to_dict(),"goal":"bound for 49 48 N 4 30 W"},w.vessels.serial)
        v.plan=[("lie_to",math.inf)]; w.vessels.add(v)
    w.run(settle); return w
def lines(w):
    for i in w.readings["strangers"]["items"]: print('      ',i['id'],'|',i.get('words') or i, )
def who(w,e):
    d=e.data or {}
    return str(d.get('id') or d.get('sail') or d.get('vessel') or d.get('target') or d.get('to') or d.get('ship') or '-')
