# two hails in the same words in one minute, a waking between, then a hail that wakes: is one told twice?
from lib import *
exec(Path(__file__).with_name('i.py').read_text().split("from freesail.agents.agent import STATION")[0].split("P=print\n",1)[1])
w=load(ck); dh=director(w,"a watch"); A=K.station_world(w,"Anna")[1]
def hail(): A.submit("hail the Bess: what news?",actor="the captain"); w.run(2)
hail(); again(w,dh,"a watch"); k=len(data(dh)); hail(); again(w,dh,"a watch"); hail(); w.submit(HAIL); w.run(3)
print(clock(w),[ (t['tick'],str(t.get('word') or '').count('what news?'),str(t.get('heard') or '').count('what news?')) for t in data(dh)[k:]],'made: 2 quiet')
