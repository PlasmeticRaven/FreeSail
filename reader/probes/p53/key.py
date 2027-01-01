import json,sys
from freesail.core import replay
from freesail.api.session import ship_factory
p=json.loads(open(sys.argv[1]).read())["save"]
n=sum("after_last_word" in e for e in p["inputs"]); print("inputs with the key in a played save:",n,"| known to this build:", "after_last_word" in replay.INPUT_KINDS)
p["inputs"].append({"tick":p["inputs"][-1]["tick"],"after_last_word":"unseat: officer, x"})
for road in (replay.BY_TRANSCRIPT,replay.BY_ACTS):
    try: replay.replay(json.loads(json.dumps(p)),ship_factory,road=road); print(road,"replayed")
    except Exception as e: print(road,type(e).__name__,str(e)[:160])
json.dump(p,open("/tmp/probes/p53/withkey.json","w"))
try: w,r=replay.load_report("/tmp/probes/p53/withkey.json",ship_factory); print("opened",r.how)
except Exception as e: print("opening it:",type(e).__name__,str(e)[:220])
