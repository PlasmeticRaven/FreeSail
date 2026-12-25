from freesail.world.ports import _track_notes, load_port, port_files
import yaml,tempfile
from pathlib import Path
T={"in":["x"],"to_sea":["x"],"from_sea":["x"],"sound":["x"]}
for which,note in [(w,{"reached_nm":v}) for w in ("in","to_sea") for v in (0,0.0001,0.5,0.51,-0.2,"near","0.2",None,True,[0.2],float("nan"),float("inf"),"0,2")]+[("from_sea",{"reached_nm":0.2}),("sound",{"reached_nm":0.2}),("in",{"reached_nm":0.2,"reach_nm":0.3}),("in",{"reach_nm":0.2}),("nowhere",{"reached_nm":0.2})]:
    d=yaml.safe_load(port_files()["falmouth"].read_text()); d["tracks"]["sound"]=["carrick-road"]; d["track_notes"]={which:note}
    for k in ("anchorage","outer_road","mooring"): 
        if isinstance(d.get(k),dict): d[k].update(lat_deg=50.1,lon_deg=-5.0); d[k].pop("feature",None)
    p=Path(tempfile.mkdtemp())/"falmouth.yaml"; p.write_text(yaml.safe_dump(d))
    try: print(which,note,"->",load_port(p).track_notes)
    except Exception as e: print(which,note,"-> REFUSED",type(e).__name__,str(e).replace(str(p.parent),"..")[:210])
