import sys,os,math,re,json; sys.path.insert(0,os.getcwd())
from datetime import datetime
from tests.test_known_truths import _sea_at,CUTTER
from tests.test_brains import put
from freesail import units
from freesail.world.geo import destination,bearing_and_distance,Position
from freesail.world.hail import answer_by_table
FR='data/ships/frigate-36.yaml'
def sea(ship=FR,at=(49.5,-5.5),when=datetime(1805,6,12,10,0),**k):
    return _sea_at(*at,ship,when,**({'climatology':True}|k))
def q(w,*o,n=330):
    for x in o:
        try: e=w.submit(x); print(f'   > {x} -> [{e.kind}] {e.text[:n]}')
        except Exception as ex: print(f'   > {x} -> STOPPED {type(ex).__name__}: {ex}'); raise
def wo(w,*o,n=330):
    for x in o: e=w.world_order(x,'t'); print(f'   >> {x} -> [{e.data.get("result")}] {e.text[:n]}')
def at(w,brg,nm): p=destination(w.position,brg,nm*1852); return {'lat_deg':p.lat_deg,'lon_deg':p.lon_deg}
def log(w,t=0,pat='.',n=240,who='us'):
    for e in w.log:
        if e.tick>=t and re.search(pat,e.kind+' '+e.text): print(f'      {who}[{e.tick-t}] {e.kind}: {e.text[:n]}')
