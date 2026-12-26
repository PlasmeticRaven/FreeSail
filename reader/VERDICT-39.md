# The notice (08151bb8) and the harbour's word of warning (5341223b)

Both on `claude/pkg-152-door-stand-by`, against dbf4de1d and 830f70b8. Python 3.11, Linux. My own programs, a browser on the harbour's page, and the repository's own bridge program; no client, model or agent program of any maker.

**PASS by 08151bb8 for the notice. PASS by 5341223b for the warning. No must. One should, a sentence of the guide.**

## The notice

**(a) Said when it should be, and only then** (tried with the real bridge program, the minute made three seconds):

| what happened | the owner is told |
|---|---|
| a stand-by held, nothing opened | nothing |
| the held call came back with the turn, then no call | once, when the time is up |
| a read, after it was said | "the watcher has come"; the words go from the line |
| the turn then in the model's hands, longer than the time | nothing more |
| the call cut, the program killed, then a turn | once, when the time is up |
| the call cut, the program closed (the station kept), then a turn | once, beside the kept words |
| the program started again, no call of the model's | it stands: a program started is not the model come |
| its first call, which only asks for the word | "has come" |
| cut as the turn opened, back and answering inside the time | nothing |

**(b) Nothing of it reaches the game or a model** (tried). One script played twice, once with the notice given twice and once with none. The same: every answer of the game to the two bridges (224,000 letters, the seatings' keys and words of the brief set aside), every result the models read, the log, the inputs, the transcripts, the save, the checkpoint's length. The first replays the same by its acts, by its transcripts and by its checkpoint. The clock read is `time.monotonic`, kept in the desk's seat alone.

**(c) Several stations: each its own** (tried): the officer wanted and named, the watcher's line untouched; the watcher's call does not take back the officer's notice. **The kept seat:** a cut and a new start inside the minute says nothing; past the minute it is said, whether the program is up again or not. That is right: only the model's call answers the turn.

**(d) The builder's reading holds.** The harness is not in the diff; `_answer` is not touched; the door's signal still wakes the wait first (`seat.bump()` is the first line of what it calls). I ran the trials' file all the same: 74 of its 98 passed and none failed before I stopped it, for time.

**S1 (a should, the guide's sentence).** Harness.md says: "A turn that one of the model's calls has brought it is in its hands, and is not counted, however long the model thinks." Of a HELD call that is not so: the turn a held stand-by brings is counted, by design and by the ruling, and a model that thinks past the minute over it is said not to have come (the first table's second row; the builder's own `test_a_turn_a_held_wait_brings_is_counted_too`). It is the commonest road of all, so the owner will meet it. Least mend, words only: say that a turn a held wait brings is counted till the model's next call, so a model that thinks for more than a minute over it is said not to have come, and has come at its call; and keep "not counted" for a turn that a call answered at once has brought.

## The warning

**(a) Where and when** (tried on 20 numbers, by the harbour's routes, and on the page itself in a browser). Said over 170 (170.5, 171, 175, 180, 200, 14330) and not at 170, 169.9, 150, 50, 0 or an empty field. On the page, with 14330, 170 and empty: when the settings are kept, under the entries shown, under the entries written.

**(b) Nothing is changed but words** (tried): for all 20, the settings file, the entry and the client's own file written are letter for letter what 830f70b8 writes. No field of the settings is new, and `load_settings` is not touched, so an older file reads the same.

**(c) The words are true of what the lead's page says was measured** (read; I measured nothing): the chat's cut at 180 seconds, the bridge closed after it. They say "the app's chat", and nothing of the Code tab. The guide says of that tab only that 300 seconds were held and longer was not tried.

**(d) Nothing of it reaches a game, a save or a model** (read): the words are made in the harbour's two answers and nowhere else, and are not in the entry.

## Plants

Eleven. Caught, nine: said each minute; never taken back; written in the log; a read no coming; the minute begun again at each look; said over 180 only; the number cut down to 170; not said at the keeping; not said at the entries. Not caught, two, and rightly: each takes away one of two guards that do the same (the harbour's sessions are kept out as the turn opens and again as the clock runs; the turn in hand is marked as it opens and again as the call is answered).

## For later, one line

- A wait in the settings that is no number ("abc") is kept unasked, and the harbour's entries then fail with a 500, on 830f70b8 too; now the keeping itself answers 500, the file being written. The page cannot send one (its field takes numbers, and a file mended by hand to "abc" is shown empty and kept as empty).

## What ran

`test_kept_seat` 129 passed; `test_agent_api` and `test_mcp_server` 184 passed; `test_harbour` 80 passed (on 5341223b); `test_trials_144` 74 of 98, as above.

## Not checked

Windows; a minute of real time in full; any real client; the rest of the trials; the branch's words above 08151bb8 but for the paragraph named.

## The probes

```python
# the notice: the same script in a game where the minute is a blink and in one where it never runs: what the bridge is sent, the log, the journals, the transcripts, the save, the checkpoint, the replay
import sys,time,threading,re; from w1b import *
from freesail.agents import kept
from freesail.core import replay
from freesail.api.session import ship_factory
line=lambda *a: print(*a,flush=True); OF="officer of the watch"
def play(blink):
    kept.WANTED_S=.05 if blink else 1e6
    t,g=mk(); sent=[]; h=g.http; 
    for m in ("get","post","request","send"):
        real=getattr(h,m); setattr(h,m,(lambda real: lambda *a,**k:(lambda r:(sent.append(r.text),r)[1])(real(*a,**k)))(real))
    a=prog(g,"officer"); whole(a,a.serve("state",{})); b=prog(g,"watcher"); whole(b,b.serve("state",{})); w=g.world; w.submit("you have the deck")
    def quiet(): time.sleep(.4) 
    A=lambda n,x: whole(a,a.serve(n,x))
    out=[]; notes=lambda: [s for s in g.said if "wanted on deck" in s or "has come" in s]
    b.serve("stand_by",{"until":"eight bells"}); out.append(A("stand_by",{"until":"eight bells"})); quiet(); n0=len(notes())
    w.submit("ask the officer how the ship lies"); quiet(); rows=[r["line"] for r in g.driver.desk.rows()] if hasattr(g.driver.desk,"rows") else g.driver.desk.lines(); n1=len(notes())
    out.append(A("readings",{})); n2=len(notes()); out.append(A("say",{"text":"She lies easy."})); quiet(); g.driver.tick(1900); quiet(); out.append(A("state",{})); out.append(A("read_log",{})); out.append(whole(b,b.serve("state",{}))); g.driver.tick(60); out.append(A("stand_down",{"note":"quiet"})); g.driver.tick(30)
    s=w.save(); s=json.loads(json.dumps(s,default=str)); 
    return dict(g=g,w=w,notes=(n0,n1,n2,notes()),rows=rows,out=out,sent=sent,log=[(e.tick,e.kind,e.text) for e in w.log.all()],save=s,tr=[h.transcript for h in w.agents.values()],ins=[dict(i) if isinstance(i,dict) else i for i in w.inputs],ck=len(replay.checkpoint_bytes(w)),t=t)
def norm(x,t):
    x=json.dumps(x,default=str).replace(str(t),"T"); x=re.sub(r"(brief_word[^:]*: *[^a-z]*)[a-z]+ [a-z]+ \d{3}",r"\1W",x); return re.sub(r"[a-z]+ [a-z]+ \d{3}(?=\. Your client)","WORD",re.sub(r'(\\*"(?:key|version|revision|sail_salt|kept_until)\\*": *)(\\*"[^"\\]*\\*"|[\d.]+)',r"\1K",re.sub(r"[0-9a-f]{16,}|tmp\w{8}","H",x)))
B,N=play(True),play(False)
line("notices with a blink",B["notes"]); line("notices with none",N["notes"]); line("rows",B["rows"])
for k in ("out","sent","log","save","tr","ins","ck"):
    x,y=norm(B[k],B["t"]),norm(N[k],N["t"]); line(k,"SAME" if x==y else "DIFFERS",len(x)); 
    if x!=y: i=next(i for i,(p,q) in enumerate(zip(x,y)) if p!=q); line("    ",x[max(0,i-100):i+100],"\n     ",y[max(0,i-100):i+100])
f=B["t"]/"z.json"; replay.save_to_file(B["w"],f); d=json.loads(f.read_text())
line("replayed",[replay.replay(json.loads(json.dumps(d)),ship_factory,road=r).log.digest()==B["w"].log.digest() for r in (replay.BY_ACTS,replay.BY_TRANSCRIPT)], "checkpoint",replay.load_report(f,ship_factory)[0].log.digest()==B["w"].log.digest())
```

```python
# the real bridge program: a held wait that a turn ends; one cut and killed; one cut, closed and started again; and what several stations are told
import sys; from w1b import *
import signal,socket,uvicorn,threading,time
from freesail.agents import kept
from freesail.ui.server import Driver,create_app
from test_kept_seat import Program,WORD,BRIEF
kept.WANTED_S=3.0
def serve():
    global d,w,said,P,sv,td
    td=pathlib.Path(tempfile.mkdtemp()); consent.Record(ID,"t","2026-10-23",consent.YES,answer="Yes.",drill="passed").write(td/"consent"); w=frigate_world(); d=Driver(w); said=[]; app=create_app(d,game="t",consent_records=td/"consent",saves_dir=td/"saves",say=said.append)
    s=socket.socket(); s.bind(("127.0.0.1",0)); P=s.getsockname()[1]; s.close(); sv=uvicorn.Server(uvicorn.Config(app,host="127.0.0.1",port=P,log_level="critical")); threading.Thread(target=sv.run,daemon=True).start(); time.sleep(2); d.stop()
notes=lambda: [s.replace("FreeSail: ","") for s in said if "wanted on deck" in s or "has come" in s]
line=lambda: next(x for x in d.desk.lines() if "watcher" in x)[-130:]
def wake():
    with d.lock: w.submit("ask the watcher what is in sight")
def held(a): h=a.ask("tools/call",{"name":"stand_by","arguments":{"until":"eight bells"}}); time.sleep(1.5); return h
def scene(lab,f):
    serve(); a=Program(P); br=a.whole(a.call("state")); wd=WORD.search(br)[1]; print("##",lab,flush=True); f(a,wd); sv.should_exit=True
def one(a,wd):
    h=held(a); time.sleep(4); print("  held 5 s, nothing opened:",notes()); wake(); a.answer(h); time.sleep(1); print("  turn brought, 1 s:",notes()); time.sleep(3.5); print("  4.5 s, no call:",notes(),"|",line()); a.call("readings"); print("  a read:",notes(),"|",line()[-60:]); time.sleep(4); print("  4 s in the model's hands:",len(notes())); a.p.kill()
def two(a,wd,how="SIGKILL"):
    h=held(a); a.send({"method":"notifications/cancelled","params":{"requestId":h}}); time.sleep(.3)
    if how=="SIGKILL": a.p.kill()
    else: a.p.stdin.close()
    a.p.wait(30); time.sleep(4); print("  cut,",how,", no turn, 4 s:",notes(),"kept",d.desk.seat_at("watcher").kept_until is not None); wake(); time.sleep(1); print("  turn open 1 s:",notes()); b=Program(P); time.sleep(1); print("  the program started again, no call yet, 2 s:",notes()); time.sleep(3); print("  5 s:",notes(),"|",line()); f=b.call("state"); print("  its first call:","held already" in f,notes()[-1:]); time.sleep(4); b.call("take_up",word=wd); time.sleep(4); print("  after the word:",len(notes())); b.p.kill()
def three(a,wd):
    h=held(a); wake(); a.send({"method":"notifications/cancelled","params":{"requestId":h}}); a.p.stdin.close(); a.p.wait(30); b=Program(P); b.call("state"); b.call("take_up",word=wd); time.sleep(4); print("  cut as the turn opened, started again and answered inside the time:",notes()); b.p.kill()
def four(a,wd):
    c=M.Bridge(GameClient(f"http://127.0.0.1:{P}","officer"),ID,wait=0.0,tell_owner=lambda s:None); whole(c,c.serve("state",{})); c.serve("stand_by",{"until":"eight bells"}); a.call("stand_by",until="eight bells") if False else None
    print("  the officer seated:",notes()); time.sleep(4)
    with d.lock: w.submit("ask the officer how she lies")
    time.sleep(4); print("  the officer asked, the watcher in hand:",notes(),"| rows",[x[-60:] for x in d.desk.lines()]); a.call("readings"); print("  the watcher's call:",len(notes())); c.serve("state",{}); print("  the officer's:",notes()); a.p.kill()
scene("a held wait",one); scene("killed",two); scene("closed",lambda a,wd:two(a,wd,"input closed")); scene("quick",three); scene("two stations",four)
```

```python
# the warning: odd and plain waits, what is kept, shown and written, on both trees; a settings file of before; the page itself
import os,sys,json,pathlib,tempfile,threading,time,re; sys.path.insert(0,os.environ["TREE"]); sys.path.insert(0,os.environ["TREE"]+"/tests")
H=pathlib.Path(tempfile.mkdtemp()); os.environ["HOME"]=str(H); os.environ["FREESAIL_DESKTOP_CONFIG"]=str(H/"mine.json"); os.environ["PATH"]=str(H)
import test_harbour as T
from own_page import PageClient
from freesail import settings as SM
out={}
for wait in (None,0,"",50,169.9,170,170.0001,170.5,171,175,180,200,14330,14400,1234567.0,-5,"200","abc",True,[1]):
    t=pathlib.Path(tempfile.mkdtemp()); p=T.Port(t); cfg=t/"Claude"/"claude_desktop_config.json"; cfg.parent.mkdir(exist_ok=True); cfg.write_text(json.dumps({"mcpServers":{"other":{"command":"x"}},"theme":"dark"}))
    with PageClient(p.app) as c:
        c._transport.raise_server_exceptions=False
        s=c.get("/api/harbour/settings").json()["settings"]; s["doors"]["desktop"]["wait"]=wait; r=c.post("/api/harbour/settings",json={"settings":s}); j=r.json() if r.status_code<500 else {}
        f=next((x for x in t.rglob("*") if x.is_file() and "wait" in x.read_text(errors="ignore")),None)
        row=[r.status_code,j.get("said",j.get("detail")),re.findall(r".*wait.*",f.read_text()) if f else None]
        for w in (False,True):
            d=c.post("/api/harbour/desktop",json={"stations":["captain"],"write":w}); q=d.json() if d.status_code<500 else {}; row+=[d.status_code,q.get("long_wait","-"),(q.get("entries") or {}).get("freesail-captain",{}).get("args",[])[-4:] if d.status_code==200 else str(q)[:80]]
        row.append(cfg.read_text().replace(str(t),"T").replace(os.environ["TREE"],"TREE")); out[repr(wait)]=row
json.dump(out,open(sys.argv[1],"w"))
for k,v in out.items(): print(k,v[:-1])
if len(sys.argv)>2:
    import uvicorn; from playwright.sync_api import sync_playwright
    t=pathlib.Path(tempfile.mkdtemp()); p=T.Port(t); srv=uvicorn.Server(uvicorn.Config(p.app,host="127.0.0.1",port=18791,log_level="error")); threading.Thread(target=srv.run,daemon=True).start(); time.sleep(2)
    with sync_playwright() as pw:
        b=pw.chromium.launch(args=["--no-sandbox"]); g=b.new_page(); g.on("dialog",lambda d:d.accept()); g.goto("http://127.0.0.1:18791/harbour"); g.wait_for_selector("#d-stations input",state="attached",timeout=90000)
        for wait in ("14330","170",""):
            g.evaluate("w=>{const e=document.querySelector('[data-set=\"doors.desktop.wait\"]'); e.value=w; e.dispatchEvent(new Event('input',{bubbles:true})); e.dispatchEvent(new Event('change',{bubbles:true}));}",wait)
            g.evaluate("()=>{const x=[...document.querySelectorAll('button')].find(b=>/keep|save/i.test(b.textContent)&&/setting/i.test(b.textContent+b.id)); window._b=x&&x.id; x&&x.click()}"); g.wait_for_timeout(900)
            g.evaluate("()=>{const x=document.querySelector('#d-stations input'); if(!x.checked) x.click()}"); k=g.evaluate("()=>document.getElementById('st-words').textContent"); g.evaluate("()=>document.getElementById('btn-desktop-show').click()"); g.wait_for_timeout(700); s1=g.evaluate("()=>document.getElementById('d-desktop-text').textContent"); g.wait_for_timeout(3000); g.evaluate("()=>{const x=document.querySelector('#d-stations input'); if(!x.checked) x.click()}"); print("   ticked before the write",g.evaluate("()=>[...document.querySelectorAll('#d-stations input:checked')].map(x=>x.value)"),"button off",g.evaluate("()=>document.getElementById('btn-desktop-write').disabled")); g.evaluate("()=>document.getElementById('btn-desktop-write').click()"); g.wait_for_timeout(700); s2=g.evaluate("()=>document.getElementById('d-desktop-text').textContent")
            hit=lambda x: re.findall(r"The desktop client's wait[^\n]*",x); print("PAGE",repr(wait),g.evaluate("()=>window._b"),"| kept:",hit(k),"| shown:",hit(s1),re.findall(r'"--wait",\s*"[^"]*"',s1),"| written:",hit(s2),repr(s2[:160]))
        f=p.settings_path; f.write_text(re.sub(r"wait: .*","wait: abc",f.read_text())); print("BY HAND",re.findall(r"wait.*",f.read_text())); g.goto("http://127.0.0.1:18791/harbour"); g.wait_for_timeout(2000); g.evaluate("()=>document.getElementById(window._b||'btn-st-save')?.click()"); g.evaluate("()=>{const x=[...document.querySelectorAll('button')].find(b=>/keep|save/i.test(b.textContent)&&/setting/i.test(b.textContent+b.id)); x&&x.click()}"); g.wait_for_timeout(900); print("  the page keeps:",g.evaluate("()=>document.getElementById('st-words').textContent")[-200:],re.findall(r"wait.*",f.read_text()))
        b.close()
```
