# ruff: noqa
"""Plants. python plants45.py 1|2 (in a copy of the hash's tree)"""
import subprocess, sys
K,B,C,O,W,R,Z="freesail/world/crews.py","freesail/world/brains.py","freesail/world/captains.py","freesail/world/orders.py","freesail/core/world.py","freesail/core/replay.py","freesail/world/scenarios.py"
P={"1":("tests/test_consort_at_anchor.py",{
 "not laid at her anchor as she comes near":(K,"    if rode:\n","    if False:\n"),
 "a free captain weighs after his hour":(B,"            bound = self.intent is None or self.intent.kind != FREE\n","            bound = True\n"),
 "her anchor put by over what she goes on with":(B,"    kept = business.get(PASSAGE_HELD) or (lying and vessel.saved_plan)\n","    kept = business.get(PASSAGE_HELD)\n"),
 "at full detail he sails on the tide":(C,"        if self.intent.kind == FREE:\n            return  # he has nowhere","        if False:\n            return  # he has nowhere"),
 "the director's clause not heard":(O,"    if len(kept) == len(clauses):\n","    if True:\n"),
}),"2":("tests/test_first_five_minutes.py",{
 "the count one too many: his first order an opening one":(Z,"    world.begun_with = len(world.inputs)  ","    world.begun_with = len(world.inputs) + 1  "),
 "the count one too few: the last opening order a hand at a replay":(Z,"    world.begun_with = len(world.inputs)  ","    world.begun_with = len(world.inputs) - 1  "),
 "carry on a hand again":(W,'    and kind not in ("person.spoke", "captain.carry_on")','    and kind not in ("person.spoke",)'),
 "the count not in the save":(W,'            **({"begun_with": n} if (n := self.__dict__.get("begun_with")) is not None else {}),\n',""),
 "an old save given a count of nought":(R,"    world.begun_with = int(begun) if begun is not None else None\n","    world.begun_with = int(begun or 0)\n"),
 "the opening line not said":(C,"        if not self._said_who_has_her:\n","        if False:\n"),
})}
G,N,T="freesail/world/signalling.py","freesail/world/reckoning.py","freesail/orders/__init__.py"
P["3"]=("tests/test_told_whoever_has_the_deck.py",{
 "not told where he has not the deck":(C,"                signalling.told_on_deck(self)\n","                pass\n"),
 "the hail of doubt made over the player's head":(G,"        if doubt and not told_only:\n","        if doubt:\n"),
 "the open watch kept over the player's head":(G,"            if not told_only:\n                _watch_open","            if True:\n                _watch_open"),
 "an old save judged by the new rule (the reply)":(G,'    if getattr(_root_world(cap), "begun_with", None) is None:\n        return\n',""),
 "an old save judged by the new rule (noon)":(N,'(ours and getattr(world, "begun_with", None) is not None)','ours'),
 "the master below at noon again":(N,"        return not handed or (ours","        return not handed or (False and ours"),
 "a longer line swallowed":(T,'        if said in ("captain: stand aside", "captain, stand aside"):','        if said.startswith("captain: stand aside"):'),
 "stand aside is no hand":(W,'and kind not in ("person.spoke", "captain.carry_on")','and kind not in ("person.spoke", "captain.carry_on", "captain.stand_aside")'),
})
Q="freesail/world/signals.py"
P["4"]=("tests/test_consort_at_anchor.py",{
 "an anchor down as she weighed asleep":(K,"        command.weighed_as_she_slept(crew)\n","        pass\n"),
 "asleep at an anchor she weighed awake":(K,"            vessel.plan = []  # weighed since","            pass  # weighed since"),
 "a plan of none as she weighs asleep":(Q,"        if not vessel.plan and brain is not None:\n            brain.planned = (","        if False:\n            brain.planned = ("),
})
t,plants=P[sys.argv[1]]
for n,(p,a,b) in plants.items():
    s=open(p).read()
    if s.count(a)!=1: print("==",n,"LINE FOUND",s.count(a)); continue
    open(p,"w").write(s.replace(a,b)); r=subprocess.run([sys.executable,"-m","pytest","-q","--slow","-n","2","-p","no:cacheprovider","--tb=no",t],capture_output=True,text=True).stdout
    print("==",n); print("\n".join("   "+l.split("::")[-1][:110] for l in r.splitlines() if l.startswith("FAILED")) or "   NOT CAUGHT",flush=True); open(p,"w").write(s)
