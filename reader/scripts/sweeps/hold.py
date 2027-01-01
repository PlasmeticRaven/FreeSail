# a frigate let go at a place, by either tree's data: the note of the bottom, the holding, and whether she lies through a gale. hold.py <lat> <lon> <from> <knots> <hours>
import sys,os; sys.path.insert(0,os.getcwd())
from datetime import datetime
from tests.test_known_truths import _gulf_at
from freesail import units
from freesail.world.geo import Position,bearing_and_distance
from freesail.world.chart import load_chart
import tests.test_tackle_orders as TT
la,lo,fr,kn,hr=map(float,sys.argv[1:6]); port=sys.argv[6]
c=load_chart('atlantic-east'); note=c.bottom_near(Position(la,lo)); print(os.path.basename(os.getcwd()),'note',repr(note),'factor',TT.A.ground_factor(note),'fathoms',round(c.depth_at(Position(la,lo))/units.FATHOM,1))
w=_gulf_at(la,lo,datetime(1805,1,15,8,0),wind_from_deg=fr,wind_speed_kn=kn,ship_heading_deg=fr,ports=[port]); print(w.submit('let go the best bower').text[:120]); w.run(1200); n=len(w.log); at=w.position; bu=[e for e in w.log if e.kind=='ship.brought_up']
w.run(int(hr*3600)); ev=[(e.kind,e.text[:90]) for e in w.log[n:] if 'drag' in e.kind or 'aground' in e.kind or 'part' in e.kind]; print('brought up',bool(bu),'| moved',round(bearing_and_distance(at,w.position)[1]),'m |',len(ev),ev[:2], '| at',w.position)
