from lib import *
w=world(pos=(37.0,-0.5),wind_speed_kn=30.); w.run(3600); m=ask(w,"0",deck=True)[1]; print("seaway",str(m["snapshot"].get("seaway"))[:400])
print(w.log and [e.text[:90] for e in list(w.log)[-3:]])
g=draw(m); save(g,"sea1h"); print(g["bytes"],g["wall"])
