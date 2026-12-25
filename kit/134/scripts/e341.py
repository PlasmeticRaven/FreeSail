"""e315's day with find341's observer beside it: OUT SCEN HOURS plain"""
import sys, os, json
sys.path.insert(0, os.getcwd()); sys.path.insert(0, "/scratch")
import find341 as F
src = open("/scratch/e315.py").read()
exec(compile(src, "e315.py", "exec"))
d = json.load(open(sys.argv[1])); d["find341"] = F.table(); json.dump(d, open(sys.argv[1], "w")); print("FIND", sys.argv[2], json.dumps(F.table(), ensure_ascii=False), flush=True)
