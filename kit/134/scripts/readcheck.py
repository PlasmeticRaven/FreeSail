"""Read a push check by its jobs' logs: readcheck.py RUN_ID [COLLECTED]. Counts by shard, failures, skips by kind."""
import json,re,subprocess,sys,collections
R="repos/PlasmeticRaven/FreeSail"; run=sys.argv[1]
def api(p,raw=False):
    r=subprocess.run(["gh","api",p],capture_output=True,text=True)
    if r.returncode: raise SystemExit(p+": "+r.stderr[:300])
    return r.stdout if raw else json.loads(r.stdout)
info=api(f"{R}/actions/runs/{run}"); print("run",run,info["head_sha"][:8],info["status"],info["conclusion"])
tot=collections.Counter(); kinds=collections.Counter()
for j in api(f"{R}/actions/runs/{run}/jobs?per_page=100")["jobs"]:
    print("\n==",j["name"],j["status"],j["conclusion"],j["started_at"],j["completed_at"])
    for s in j.get("steps") or []:
        if s["conclusion"] not in ("success",None): print("   step",s["name"],s["conclusion"])
    if j["conclusion"]=="skipped" or j["status"]!="completed": continue
    log=[re.sub(r"\x1b\[[0-9;]*m","",re.sub(r"^\S+Z ","",l)) for l in api(f"{R}/actions/jobs/{j['id']}/logs",True).splitlines()]
    n=0
    for l in log:
        if re.search(r"\d+ (passed|failed|error).* in [\d.]+s",l):
            print("  ",l); n+=1
            if "deselected" not in l:
                for a,b in re.findall(r"(\d+) (passed|failed|skipped|xfailed|xpassed|errors?|rerun)",l): tot[b]+=int(a)
        if re.match(r"(FAILED|ERROR) ",l) or "worker 'gw" in l or "Timeout" in l and "timeout" not in l: print("   !!",l[:220])
        m=re.match(r"SKIPPED \[(\d+)\] (\S+?):\d+: (.*)",l)
        if m: kinds[(m[3][:110])]+=int(m[1])
        if re.search(r"items|collected \d|tests? collected|left out",l) and len(l)<200: print("   ",l)
print("\nTOTAL",dict(tot),"=",sum(tot.values()),"collected",sys.argv[2] if len(sys.argv)>2 else "-")
for k,v in kinds.most_common(): print(f"  {v:4} {k}")
