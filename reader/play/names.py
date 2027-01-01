import os,sys; sys.path.insert(0,os.getcwd()); sys.path.insert(0,"reader/play"); import fight as F
from pathlib import Path
from freesail.core import replay; from freesail.api.session import ship_factory
def s(w,*t):
    for x in t: e=w.submit(x); print("   ",x,"->",e.text[:230])
if sys.argv[1]=="names":
    w=F.begin("b-frigate-36"); w.run(900); print("frigate")
    s(w,"go to the cutter","come alongside"); w.run(60)
    s(w,"go to the gig","go to the long-boat","go to the longboat","go to the small boat","hoist out the barge"); w.run(700)
    s(w,"the boat","go to the boat","the boat","come alongside"); w.run(60); s(w,"the boat","go to the pinnace","come alongside"); w.run(60)
    s(w,"the boat","send the barge to the merchant brig with the boatswain","send the boat to the merchant brig with the boatswain","go to the pinnace","go to the barge","go to the launch","the boat","cut the pinnace adrift","veer the jolly boat astern","tow her with the boat"); w.run(900)
    s(w,"go to the pinnace","the boat"); w.run(1800); s(w,"the boat","cut the barge adrift","the boat","go to the pinnace","go to the launch","the boats","send the boat to the merchant brig","tow her with the boat")
if sys.argv[1]=="make":
    w=F.begin("b-corvette-20"); w.run(900); replay.save_to_file(w,"/tmp/claude-0/s/268865888708/scratchpad/old.json"); print("made")
if sys.argv[1]=="read":
    w,r=replay.load_report("/tmp/claude-0/s/268865888708/scratchpad/old.json",ship_factory); print(r.how,r.words[:3]); s(w,"go to the jolly boat","go to the boat","tow her with the boat","the boats")
    w=replay.replay(replay.load_file(Path("/tmp/claude-0/s/268865888708/scratchpad/old.json")),ship_factory); print("replayed"); s(w,"go to the jolly boat")
