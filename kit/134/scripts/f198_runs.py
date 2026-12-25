"""Fault 198's measure, the shipped runs: the reading taken every minute of every far ship on a leg at sea
and nothing changed ("watch"): where it would first have acted. Usage (cwd = tree): f198_runs.py OUTDIR HOURS [filters]"""
import sys, os, glob, json
sys.path.insert(0, os.getcwd()); sys.path.insert(0,"/scratch")
from multiprocessing import Pool
OUT=sys.argv[1]; HOURS=float(sys.argv[2]); FILT=sys.argv[3].split(",") if len(sys.argv)>3 else []
def job(path):
    import time, f198
    from freesail.world.scenarios import begin, load_scenario, make_scenario_world
    f198.install("watch"); sf=load_scenario(path); w=make_scenario_world(sf); begin(w,sf); t=time.time()
    w.run(int(HOURS*3600)); c=f198.COST
    return path,{"rec":f198.REC,"wall":time.time()-t,"cost":list(c),"digest":w.log.digest()[:16],"lines":len(w.log)}
if __name__=="__main__":
    items=[p for p in sorted(glob.glob("data/scenarios/*.yaml")) if not FILT or any(f in p for f in FILT)]
    os.makedirs(OUT,exist_ok=True); items=[p for p in items if not os.path.exists(f"{OUT}/{os.path.basename(p)}.json")]
    with Pool(int(os.environ.get("NPROC","2")),maxtasksperchild=1) as pool:
        for path,o in pool.imap_unordered(job,items):
            json.dump(o,open(f"{OUT}/{os.path.basename(path)}.json","w")); R=o["rec"].values(); s=lambda k:round(sum(r[k] for r in R))
            print(os.path.basename(path),"far ships",len(R),"min",s("min"),"beat",s("beat"),"beat<3",s("beat_near3"),"foul beat",s("foul_beat"),"foul lay",s("foul_lay"),"over",s("over"),"first",sorted((r["first_foul"],r["name"]) for r in R if r["first_foul"])[:2],"reading s",round(o["cost"][1]+o["cost"][3],1),"of",round(o["wall"]),flush=True)
