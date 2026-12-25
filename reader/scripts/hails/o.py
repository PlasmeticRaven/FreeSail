from lib import *
exec(Path(__file__).with_name('i.py').read_text().split("from freesail.agents.agent import STATION")[0].split("P=print\n",1)[1])
w=load(ck); dh=director(w,"a watch"); A=K.station_world(w,"Anna")[1]
for i in(1,2,3):
    A.submit(f"hail the Bess: n{i}",actor="the captain"); w.run(3)
    if not dh.agent.standing_by: again(w,dh,"a watch")
w.submit(HAIL); w.run(3); t=data(dh)[-1]; print([k for k in t]); s=dh.model.seen[-1][-1]; print(type(s.content), len(t['heard']))
