# ruff: noqa
"""A station let go and taken again, with leave given before (B) and after (A): what stands in play
(no load), by checkpoint and by replay, and what play says of it.
make <dir> [scene...] / load <dir> [scene...], as officer_scenes.py."""
import sys, shutil
from pathlib import Path
from freesail.agents import Fake, Harness, SamplingPolicy
from freesail.agents.agent import officer
from freesail.agents.seat import seat_player
from freesail.api.session import ship_factory
from freesail.core import replay
from officer_scenes import Mind, seat, O, stands, may
T="tell the officer "
B=[T+"to set the royals","you may tack ship"]; A=[T+"to heave to"]
SCENES={
 "down_none":[*B,"DOWN","AGAIN"], "down_after":[*B,"DOWN","AGAIN",*A,"you may wear ship"],
 "down_same":[*B,"DOWN","SAME",*A], "own_down":[*B,"OWN","AGAIN",*A], "opted":[*B,"OPT","AGAIN",*A],
 "thrice":[*B,"DOWN","AGAIN",*A,"DOWN","AGAIN","you may wear ship","DOWN","AGAIN","you may tack ship"],
 "pause":[*B,"PAUSE","resume the officer of the watch",*A],
 "deck":[*B,"you have the deck","i have the deck",*A],
 "to_player":[*B,"DOWN","PLAYER",*A], "empty":[*B,"DOWN"],
 "empty_word":[*B,"DOWN",T+"to wear ship","AGAIN"],
 "same_words":[*B,"DOWN","AGAIN",T+"to set the royals"],
 "back_over":[*B,"DOWN","AGAIN","you may tack ship",T+"belay that"],
}
def play(n):
    from tests.test_knowledge import world_at
    w=world_at(); mind=Mind(); h=seat(w,officer,mind)
    for x in SCENES[n]:
        if x=="DOWN": w.submit(f"stand down the {O}")
        elif x=="OWN": h.door_act("stand_down","All well.","the stand_down tool")
        elif x=="OPT": h.door_act("leave","Enough.","the opt_out tool",final=False)
        elif x in("AGAIN","SAME"): h.reseat(Fake([mind],loop=True),identity="another" if x=="AGAIN" else h.model_name,door="runner")
        elif x=="PLAYER": seat_player(w,"officer")
        elif x=="PAUSE": h.pause("the test's pause")
        else:
            e=w.submit(x)
            if e.kind=="order.rejected": print("   REFUSED",e.text[:150])
        w.run(5)
    return w
def st(w):
    from freesail.agents.harness import holder_of
    from freesail.world import reports
    h=holder_of(w,O)
    if h is None: h=w.agents[O]
    a=h.agent
    if hasattr(reports,"heard_at_load") or hasattr(reports,"leaves_of"): return [x[1] for x in reports.leaves_of(w.ship,a)]
    return (list(a.told),[g.said() for g in a.grants])
if __name__=="__main__":
    what,d,*only=sys.argv[1:]; d=Path(d); d.mkdir(parents=True,exist_ok=True)
    for n in only or SCENES:
        p=d/f"{n}.json"
        try:
            if what=="make":
                w=play(n); replay.save_to_file(w,p)
                print(n,"PLAY",st(w),"| said:",[e.text[-140:] for e in w.log if "lapsed" in e.text])
            else:
                w,r=replay.load_report(p,ship_factory); q=d/f"{n}-r.json"; shutil.copy(p,q)
                v,rr=replay.load_report(q,ship_factory,replay_anyway=True)
                print(n,"same" if st(w)==st(v) else "DIFFER",r.how,st(w),rr.how,st(v),[x[:110] for x in r.words if "lapsed" in x])
        except Exception as e:
            import traceback; print(n,"ERROR"); traceback.print_exc(limit=-3)
