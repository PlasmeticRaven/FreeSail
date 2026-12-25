import subprocess,sys,os
S="/scratch"; T=S+"/trkM"; F=T+"/freesail/world/captains.py"; P=T+"/freesail/world/ports.py"
src=open(F).read(); psrc=open(P).read()
def m(old,new,s=src):
    assert s.count(old)==1,(s.count(old),old); return s.replace(old,new)
M={
 "whole": (src,psrc),
 "only marks short of the road": (m("in out[:road] if road else out[:-1]:\n","in out[:road or 0]:\n"),psrc),
 "road itself taken too": (m('                if leg.kind != "out":\n                    leg.kind, leg.reached_nm = "channel", near','                leg.kind, leg.reached_nm = "channel", near'),psrc),
 "inward figure not read": (m("reached = 0.4 if near is None else near","reached = 0.4"),psrc),
 "not shaped at under way": (m('if "ship.under_way" in kinds and leg.kind == "channel":','if False:'),psrc),
 "shaped while weighing": (m('if leg.kind == "channel" and self._weighing(p):','if False:'),psrc),
 "never stands on": (m('if leg.kind == "channel" and after.kind == "out" and self._foul_for(after):','if False:'),psrc),
 "stands on for good": (m('if self._business.get("stands_on") and not self._foul_for(leg):','if False:'),psrc),
 "never laid again off the line": (m("return off >= units.POINT","return False"),psrc),
 "passed abeam not for channel": (m('elif leg.kind != "channel" and (\n            leg.kind not in ("to", "out") or self.leg_i == 0 or leg.reached_nm > 1.0\n        ):','elif leg.kind not in ("to", "out") or self.leg_i == 0 or leg.reached_nm > 1.0:'),psrc),
 "any figure read": (src,m('if which not in REACHED_TRACKS or not 0.0 < near <= REACHED_MOST_NM:','if False:',psrc)),
}
for name,(a,b) in M.items():
    if name not in ("whole","stands on for good","passed abeam not for channel"): continue
    open(F,"w").write(a); open(P,"w").write(b)
    r=subprocess.run([S+"/venv311/bin/python","-m","pytest","tests/test_captains.py","tests/test_ports.py","-k","stands_on_till","-q","-p","no:cacheprovider"],cwd=T,capture_output=True,text=True)
    f=[l.split("::")[1][:90] for l in r.stdout.splitlines() if l.startswith("FAILED")]
    print(f"{name}: {'none fails' if not f else f}",flush=True)
open(F,"w").write(src); open(P,"w").write(psrc)
