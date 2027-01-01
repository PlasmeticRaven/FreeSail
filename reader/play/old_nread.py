import os,sys; sys.path.insert(0,os.getcwd()); from freesail.core import replay; from freesail.api.session import ship_factory
for n in sys.argv[2:]:
    w,r=replay.load_report(f"{sys.argv[1]}/{n}.json",ship_factory); print(n,"|",r.words[-1]," | in the game's log:",[e.text[:150] for e in w.log if "every boat" in e.text],"| who knows:",w.submit("engage the Gloire to starboard").text[:160] if n[0]=="f" and n!="first300" else "")
