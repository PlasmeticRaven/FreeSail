# sail one pinned day of one tree and write its log line by line. day.py ROOT NAME OUT
import sys,os,json,hashlib,time
root,name,out=sys.argv[1:4]; os.chdir(root); sys.path[:0]=[root,root+"/tests"]
t0=time.time()
def trial(n):
    import test_captain_trials as T; return T.trial(n)
def kt():
    import test_known_truths as K; return K
D={"stranger":lambda:trial("trial-station-stranger"),"gale":lambda:trial("trial-station-gale"),"lee":lambda:trial("trial-station-lee-shore"),
"privateer":lambda:trial("trial-trade-stranger"),"thick":lambda:trial("trial-trade-thick"),
"day5a":lambda:kt().the_gate_day_under_systems(),
"passage":lambda:kt().the_passage(kt().GATE_5B_PASSAGE,kt().GATE_5B_HOURS),
"schooner":lambda:kt().the_passage(kt().GATE_5B_PASSAGE_SCHOONER,kt().GATE_5B_SCHOONER_HOURS),
"cruise":lambda:kt().the_scenario_whole(kt().GATE_5C_CRUISE,kt().GATE_5C_CRUISE_HOURS,kt().GATE_5C_CRUISE_SAVE_TICK),
"merchant":lambda:kt().the_scenario_whole(kt().GATE_5C_MERCHANT,kt().GATE_5C_MERCHANT_HOURS,kt().GATE_5C_MERCHANT_SAVE_TICK),
"intent":lambda:kt().the_scenario_whole(kt().GATE_6A_INTENT,kt().GATE_6A_INTENT_HOURS,kt().GATE_6A_INTENT_SAVE_TICK),
"fake":lambda:kt().the_passage_under_the_fake_captain(kt().GATE_5C_MERCHANT,kt().GATE_5C_MERCHANT_HOURS,kt().GATE_6A_FAKE_CAPTAIN_ORDERS)}
r=D[name]()
def world(x):
    if hasattr(x,"log") and hasattr(x,"clock"): return x
    for y in (x if isinstance(x,(tuple,list)) else ()):
        w=world(y)
        if w is not None: return w
w=world(r); ev=list(w.log)
with open(out,"w",encoding="utf-8",newline="\n") as f:
    for e in ev:
        d=e.to_dict(); f.write(json.dumps(d,sort_keys=True,default=str,ensure_ascii=False)+"\n")
s=w.ship.state if hasattr(w.ship,"state") else None
print(json.dumps({"day":name,"lines":len(ev),"digest":w.log.digest()[:16],"tick":w.clock.tick,"secs":round(time.time()-t0)}),flush=True)
