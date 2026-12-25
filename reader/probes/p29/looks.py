# the ships whose drawing the seven change, one tree at a time.  looks.py OUT TAG
import sys,os; sys.path.insert(0,'/tmp/probes/p28')
from lib import *
for ship,face,set_ in (("xebec","60",1),("xebec","110",0),("polacre","60",0),("polacre","70",1),("lugger","120",1),("lugger","300",1),("bilander","240",1),("cutter","90",0),("razee-44","100",0)):
    w=world(ship=ship,hour=10,pos=(37.0,-0.5),heading=60.)
    if set_: w.submit("set plain sail"); w.run(1500)
    else: w.run(5)
    r=ask(w,face)[1]; r["orbit"]["zoom"]=.6; g=draw(r); Image.fromarray(g["img"].astype("uint8")).save(f"{sys.argv[1]}/look_{ship}_{face}_{sys.argv[2]}.png"); print(ship,face,round(g["wall"],1),flush=True)
