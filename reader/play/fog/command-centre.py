"""command-far.py's road (the captain takes command of a brig off Falmouth and sails on in her) (the scene's own low), and the place the weather's systems are asked about written down each time: whose is it? command-centre.py K"""
import sys; K=sys.argv[1]; src=open(K+'/command-far.py').read()
src=src.replace("first=w.own;","first=w.own; asked=[]; old=w.systems.locate\ndef spy(la,lo,x,y): asked.append((round(la,3),round(lo,3))); return old(la,lo,x,y)\nw.systems.locate=spy;",1)
src=src.replace("row(w,f'{k+1} h on');","q=w.players.position; f=first.position; print(f'{k+1} h on: player in {w.players.id} at ({q.lat_deg:.3f}, {q.lon_deg:.3f}), first ship at ({f.lat_deg:.3f}, {f.lon_deg:.3f}) awake {getattr(first,\"awake\",None)}; systems last asked about {asked[-1]}; drawn about {w.systems.centre_km}');",1)
exec(compile(src,'command-far','exec'))
