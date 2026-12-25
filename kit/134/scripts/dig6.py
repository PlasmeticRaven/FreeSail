import sys, os, glob, json
from multiprocessing import Pool
sys.path.insert(0, os.getcwd())
OUT=sys.argv[1]; HOURS=float(sys.argv[2]); FILT=sys.argv[3].split(",") if len(sys.argv)>3 else []
def job(path):
    from freesail.world.scenarios import begin, load_scenario, make_scenario_world
    sf=load_scenario(path); w=make_scenario_world(sf); begin(w,sf)
    out=[]
    for _ in range(int(HOURS)):
        w.run(3600)
        vs=[[v.id,round(v.position.lat_deg,7),round(v.position.lon_deg,7)] for v in w.sea_vessels.vessels]
        logs=[[h.id,h.log.digest()[:16],len(h.log)] for h in w.hulls.values()] if hasattr(w.hulls,"values") else []
        out.append([w.clock.tick,w.log.digest()[:16],len(w.log),vs,logs])
    return path,out
if __name__=="__main__":
    items=[p for p in sorted(glob.glob("data/scenarios/*.yaml")) if not FILT or any(f in p for f in FILT)]
    os.makedirs(OUT,exist_ok=True)
    items=[p for p in items if not os.path.exists(f"{OUT}/{os.path.basename(p)}.json")]
    with Pool(int(os.environ.get("NPROC","2")),maxtasksperchild=1) as pool:
        for path,out in pool.imap_unordered(job,items):
            json.dump(out,open(f"{OUT}/{os.path.basename(path)}.json","w")); print(path,out[-1][1],out[-1][2],len(out[-1][3]),flush=True)
