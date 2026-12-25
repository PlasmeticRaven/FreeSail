# ruff: noqa
"""The mended test of the player ashore, against what it is there to catch: python plants34.py <letter> <copy>"""
import sys
n,d=sys.argv[1:]; M="freesail/world/movement.py"; C="freesail/world/captains.py"; H="freesail/agents/harness.py"
P={"A":[(M,'if not person.aboard and verb in ("send the boat", "send for"):','if False:')],            # he may send the ship's boat from the quay
"B":[(M,'    if person is None or person.aboard or _in_the_boat_at_the_side(world, person):\n        return None\n    if actor == "captain" and knowledge','    return None\n    if actor == "captain" and knowledge')],   # his words from the quay are heard aboard
"E":[(C,'if ends and not self.stand_in:','if ends:')],
"F":[(H,'        if was and not cap.seated:\n','        if False:\n')]}
for f,o,r in P[n]:
    p=f"{d}/{f}"; s=open(p).read(); assert s.count(o)==1,(n,s.count(o)); open(p,"w").write(s.replace(o,r))
