import sys
from pathlib import Path
import pytest
sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_outside_door import seated, MODEL  # noqa
from freesail import settings as S
from freesail.agents import director as D, consent, codex
from freesail.ui import harbour as H
W="another-made-up-model, the director's"
def keep(s,**doors):
    c=S.load_settings(s.harbour.settings_path)
    for d,on in doors.items(): c["doors"][d]["director_seats"]=on
    r=s.g.http.post("/api/harbour/settings",json={"settings":c}); assert r.status_code==200,r.text
def R(s): return s.g.driver.desk.records_dir
def director(s):
    consent.Record(W,"a test runtime","2026-10-23",consent.YES,answer="Yes.",drill="passed").write(R(s))
    s.g.world.consent_records_dir=R(s)
    r=s.g.http.post("/api/agents/director",json={"model_name":W,"door":"mcp"}); assert r.status_code==200,r.text
    return r.json()
def reply(s,a,*calls):
    return s.g.http.post("/api/agents/director/reply",json={"text":"","calls":[{"name":n,"args":x} for n,x in calls],"key":a["key"]}).json()
def test_real(seated,capsys):
    s=seated(enabled=False); s.grant(); w=s.g.world
    keep(s,codex=True); keep(s,codex=False)  # nobody seated: nothing is told and nothing fails
    a=director(s); h=D.seated(w); n=lambda:[x for x in h.agent.notices if "seats through" in x]
    out=[("seated, before",n())]
    keep(s,codex=False); out.append(("saved, not turned",n()))
    keep(s,codex=True); out.append(("on",n())); keep(s,codex=True); out.append(("on again",len(n())))
    r=reply(s,a,("stand_by",{"until":"ten minutes"})); s.g.driver.tick(700); r=reply(s,a,("stand_by",{"until":"ten minutes"}))
    import json; txt=json.dumps([getattr(x,"__dict__",x) for x in h.turns],default=str)
    out.append(("in the director's turns, times",txt.count("turned on your seats through"),"left waiting",len(n())))
    s.g.driver.tick(700); reply(s,a,("stand_by",{"until":"ten minutes"})); txt=json.dumps([getattr(x,"__dict__",x) for x in h.turns],default=str)
    out.append(("a sample later, times",txt.count("turned on your seats through")))
    keep(s,claude=True); out.append(("second door, no program",len(n())))
    s.enable(); keep(s,codex=False); out.append(("tick off with the variable on",n(),s.harbour.codex_seat_refusal()))
    out.append(("log lines",[e.text for e in w.log if "seats through" in e.text]))
    with capsys.disabled():
        print()
        for x in out: print("  ",x)
        print("   REFUSAL:",codex.SEATS_OFF_WORDS); 
def test_values(seated,capsys):
    s=seated(enabled=False); p=s.harbour.settings_path; keep(s,codex=True); base=p.read_text(); r=[]
    for v in ("true","True","yes","on","'true'","1","[true]","null","TRUE"):
        p.write_text(base.replace("director_seats: true","director_seats: "+v,1)); r.append((v,s.harbour.codex_seat_refusal() is None))
    import re; t2=re.sub(r"\n *director_seats: true","",base,count=1); assert t2!=base; p.write_text(t2); r.append(("absent",s.harbour.codex_seat_refusal() is None))
    bad=S.load_settings(None) if False else S.DEFAULTS
    import copy; c=copy.deepcopy(S.DEFAULTS); c["doors"]["codex"]["director_seats"]="yes"
    x=s.g.http.post("/api/harbour/settings",json={"settings":c}); r.append(("page sends 'yes'",x.status_code,x.text[:160]))
    with capsys.disabled(): print("\n  ",r)
