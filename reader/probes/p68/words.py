"""V67: what is answered while a sail is shut in behind the land, and another is in sight or none: orders that name her, name another thing, or name nobody. from a tree's root."""
import sys; sys.path[:0]=["."]
from tests.test_sight import _Scene,OFF_THE_POINT,BEHIND_IT
c=_Scene(); c.minutes(OFF_THE_POINT,2); c.minutes(BEHIND_IT); w=c.w; words=c.look.shut_in_words(w); print("words:",words)
kind=words.removeprefix("the ").split(" is shut")[0]
def say(o):
    try: e=w.submit(o); t=f"{e.kind} | {e.text}"
    except Exception as x: t=f"{type(x).__name__} {x}"
    print(f"  {'SHUT' if 'shut in' in t else '    '} {o:38s} {t[:230]}",flush=True)
named=[f"the bearing of the {kind}",f"where is the {kind}",f"what is the {kind}","what sail is in sight","the strangers","the chase","give chase",f"give chase to the {kind}","make her out",f"make out the {kind}",f"hail the {kind}","engage her",f"engage the {kind}",f"steer for the {kind}",f"keep the {kind} in sight",f"follow the {kind}",f"keep station on the {kind}",f"make the private signal to the {kind}",f"send the boat to the {kind}",f"what colours does the {kind} show",f"the distance of the {kind}"]
other=["where is the cook","where is the surgeon","where is Mr Pearce","where is the boat","where is the launch","where is the wind","where is Falmouth","where is the Lizard","where is the enemy","where is the land","where is she","where are we","the bearing of the land","the bearing of the enemy","the bearing of the cook","the bearing of the frigate","where is the frigate","where is the sail","where is a ship","give chase to the frigate","give chase to the Spaniard","hail the boat","hail the shore","hail the masthead","steer for the frigate","where is the chase","where is my hat","where is the Nancy"]
print("-- of her"); [say(o) for o in named]; print("-- of something else"); [say(o) for o in other]
