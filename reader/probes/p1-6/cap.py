# the standing order of the shipped captains' books with our own ships alone in sight, and with a prize
import sys; sys.path[:0]=[".","tests"]
import pathlib
from tests import test_sail_keys_ours as T
tmp=pathlib.Path(sys.argv[1])/"kk6"; tmp.mkdir(exist_ok=True)
def go(tag,w,name):
    print("==",tag,"| a stranger in sight:",end=" ")
    for r in("a stranger in sight",):
        try: print(w.readings.value(r))
        except Exception as e: print(type(e).__name__,str(e)[:80])
    e=w.submit('standing order "close the stranger": every glass, if a stranger in sight is in sight then give chase'); print("  ",e.kind,e.text[:100]); n=len(w.log); w.run(5500)
    for x in list(w.log)[n:]:
        if "chase" in x.text.lower() or "stranger" in x.text.lower(): print("   ",x.tick,x.severity.value,x.kind,x.text[:150])
w,c,l=T._a_consort_and_a_liar(tmp,"49 30.05 N 5 29.95 W"); l.done=True; w.run(60); go("our British consort alone",w,"Active")
w,p,l=T._a_prize_and_a_liar(T.PRIVATEER); l.done=True; w.run(60); go("our French-built prize alone",w,"Hope")
