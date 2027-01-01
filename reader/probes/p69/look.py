"""V68: what a deck has of the marks at places of my choosing, by the eye and the glass."""
from shot import *
N=datetime(1805,6,14,11,0)
for tag,p,fid,g,reg in (("gr-jardin-low",Position(48.675,-2.06),"le-grand-jardin","low","atlantic-east"),("st-malo",Position(48.66,-2.06),"st-malo-church","none","atlantic-east"),("conchee",Position(48.675,-2.06),"la-conchee","low","atlantic-east"),("needles",off("needles-cliff-light",250,2.0),"needles-cliff-light","none","atlantic-east"),("dover",off("dover-castle",150,1.5),"dover-castle","none","atlantic-east"),("genoa",None,None,None,None),("galeras",off("galeras-castle",175,2.0),"galeras-castle","none","atlantic-east"),("lizard-sea",off("lizard-lights",180,2.0),"lizard-lights","none","atlantic-east"),("stiff",off("stiff-light",20,1.5),"stiff-light","none","atlantic-east")):
    if p is None: continue
    when=datetime(1805,6,13,13,0) if "low" in tag or tag=="conchee" else N
    w=world(p,when,reg); f=CH.features[fid]; print(tag,"tide",round(w.tide_height_m,1),"depth",CH.depth_at(p),"in sight",len(ids(w)),fid in ids(w)); shot(w,tag,f.position,g)
