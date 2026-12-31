# ruff: noqa
"""The owner's exit met from the station's side: the real game server in a process of its own, our own bridge program with a scripted caller (no model, no client), and a real Ctrl-C.
python exit.py <scene> ... (cwd a tree). The console of the game, and every result the station was given, are printed."""
import sys, json, time, signal, subprocess, tempfile, threading, socket, queue, re, os
from pathlib import Path
import httpx
R=Path.cwd(); sys.path[:0]=[str(R),str(R/"tests")]
from freesail.agents import consent
W="made-up-chat-model, as the client lists it"
SCEN=os.environ.get("SCEN","data/scenarios/first-action.yaml")
def port():
    with socket.socket() as s: s.bind(("127.0.0.1",0)); return s.getsockname()[1]
class Game:
    def __init__(s,d=None,load=None,time_=10,extra=()):
        s.d=d or Path(tempfile.mkdtemp()); s.port=port(); consent.Record(W,"t","2026-12-31",consent.YES,answer="Yes.",drill="passed").write(s.d/"consent") if not (s.d/"consent").exists() else None
        a=[sys.executable,"-u","-m","freesail.ui.server","--port",str(s.port),"--time",str(time_),"--consent-records",str(s.d/"consent"),"--saves",str(s.d/"saves"),*(["--load",str(load)] if load else ["--scenario",SCEN]),*extra]
        s.out=[]; s.p=subprocess.Popen(a,cwd=R,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True); threading.Thread(target=lambda:[s.out.append((time.time(),l.rstrip())) for l in s.p.stdout],daemon=True).start()
        s.h=httpx.Client(base_url=f"http://127.0.0.1:{s.port}",timeout=60)
        for _ in range(240):
            try: s.h.get("/api/ship"); break
            except Exception: time.sleep(.25)
        else: print("NO GAME",s.out[-20:])
        s.h.headers["x-freesail-page"]=re.search(r'name="freesail-page" content="([^"]+)"',s.h.get("/").text)[1]  # the owner's page, opened as a browser opens it
    def order(s,t): r=s.h.post("/api/order",json={"text":t}); j=r.json(); return str(j)[:300]
    def drive(s,**k): return s.h.post("/api/driver",json=k).json()
    def end(s): s.t0=time.time(); s.p.send_signal(signal.SIGINT)
    def gone(s,t=150):
        try: s.p.wait(t); return round(time.time()-s.t0,1)
        except subprocess.TimeoutExpired: s.p.kill(); return "NEVER"
    def said(s): return [(round(t-getattr(s,"t0",t),1),l) for t,l in s.out if l]
    def saves(s): return sorted((s.d/"saves").glob("*.json"),key=lambda p:p.stat().st_mtime)
class Station:
    """Our bridge, and a scripted caller at its pipe."""
    def __init__(s,g,station="officer",wait=50,ship="",ident=W):
        a=[sys.executable,"-m","freesail.agents.mcp_server","--game",f"http://127.0.0.1:{g.port}","--station",station,"--model-name",ident,"--wait",str(wait),*(["--ship",ship] if ship else [])]
        s.err=[]; s.p=subprocess.Popen(a,cwd=R,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True); s.q=queue.Queue(); s.n=0; s.box={}
        threading.Thread(target=lambda:[s.q.put(json.loads(l)) for l in s.p.stdout],daemon=True).start(); threading.Thread(target=lambda:[s.err.append(l.rstrip()) for l in s.p.stderr],daemon=True).start()
        s.wait(s.ask("initialize",{"protocolVersion":"2025-11-25","capabilities":{},"clientInfo":{"name":"stand-in","version":"0"}})); s.send({"method":"notifications/initialized"}); s.brief=s.whole("state")
    def send(s,m): s.p.stdin.write(json.dumps({"jsonrpc":"2.0",**m})+"\n"); s.p.stdin.flush()
    def ask(s,m,p): s.n+=1; s.send({"id":s.n,"method":m,"params":p}); return s.n
    def wait(s,i,t=70):
        end=time.time()+t
        while i not in s.box:
            try: m=s.q.get(timeout=max(.1,end-time.time()))
            except queue.Empty: return {"content":[{"text":"<<no answer>>"}]}
            if "id" in m: s.box[m["id"]]=m.get("result",m)
        return s.box.pop(i)
    def go(s,name,**a): return s.ask("tools/call",{"name":name,"arguments":a})
    def text(s,i,t=70): r=s.wait(i,t); return "\n".join(c.get("text","") for c in r.get("content",[])) or str(r)[:500]
    def call(s,name,**a): return s.text(s.go(name,**a))
    def whole(s,name,**a):
        o=[s.call(name,**a)]
        while "the result is not whole" in o[-1]: o.append(s.call("state"))
        return "\n".join(o)
def P(t,x,n=900): print(f"--- {t}:\n{x[:n]}",flush=True)
def book(p,name="officer"):
    d=json.loads(Path(p).read_text()); o=[]
    for a in d.get("agents") or []:
        if name in str(a.get("station") or a.get("name") or a)[:200]: o.append(a)
    return d,o
def show_save(g,note):
    for p in g.saves():
        raw=p.read_text(); d=json.loads(raw); print("   save",p.name,"tick",d.get("end_tick"),"checkpoint",p.with_suffix(".checkpoint").exists(),"note in it",note in raw, "| inputs:",[{k:(str(v)[:90]) for k,v in e.items()} for e in d["inputs"][-4:]])
def agent(g): return str([a for a in g.h.get("/api/state").json().get("agents",[])])[:700]
def begin(station="officer",deck=True,**k):
    g=Game(**k); s=Station(g,station)
    if deck: print("deck:",g.order("you have the deck")[:260]); print("leave:",g.order("tell the officer: you may make and shorten sail at your own judgement tonight")[:300]); print("agents:",agent(g))
    return g,s
def hold(g,s,until="eight bells"):
    print("  tick before",g.h.get("/api/state").json().get("tick"))
    
    g.drive(action="go"); s.call("state")
    for _ in range(6):
        i=s.go("stand_by",until=until); t=s.text(i,6)
        if t=="<<no answer>>": break
        print("  (a turn first:",t[:110].replace("\n"," "),")")
    print("  held, standing by; tick",g.h.get("/api/state").json().get("tick")); return i
def reopen(g,note,station="officer"):
    p=g.saves()[-1]; h=Game(d=g.d,load=p); h.t0=time.time(); print("=== opened again:",[l for t,l in h.out if "agent" in l or "station" in l or "oaded" in l][:6]); s=Station(h,station)
    P("the brief it is given (its journal, how it left)",s.brief,0); b=s.brief
    for w in ("ended the game","stood down","left","deck","leave","your own word","journal"):
        for m in list(re.finditer(re.escape(w),b))[:60]: pass
    lines=[l for l in b.splitlines() if re.search(r"ended the game|stood down|station was|seated|you left|your own word|opted|chose|"+re.escape(note[:30]),l)]
    print("   lines of the brief on it:",*[("\n      "+l[:420]) for l in lines][:14])
    print("   the deck:",[l[:260] for l in b.splitlines() if re.search(r"has the deck|have the deck|deck is",l)][:5]); r=s.call("read_journal") if 0 else ""; print("   LEAVES/DECK in brief:",[l[:300] for l in b.splitlines() if re.search(r"off watch;|you may (now )?(also )?(alter|set|make)|captain's leave|by his leave|leave:",l)][:6]); P("read_journal",s.whole("read_journal"),1800); print("   the ship's log tail:",[l["text"][:230] for l in h.h.get("/api/log").json()[-6:]]); A=[a for a in h.h.get("/api/state").json().get("agents",[])]; print("   agents:",str(A)[:600]); h.end(); s2=s.p.poll(); 
    s.go("stand_by",until="a glass"); time.sleep(3); s.go("stand_by",until="a glass"); print("   ended in",h.gone()); return b
def note():
    g,s=begin(); i=hold(g,s); g.end(); t=s.text(i); P(f"told, {time.time()-g.t0:.1f} s after Ctrl-C",t); N="The brig to leeward is the Fly; I meant to close her at daylight."
    P("journal",s.call("journal",note=N)); P("stand_by again",s.call("stand_by",until="eight bells")); print("the game's end, s:",g.gone()); print(*g.said()[-9:],sep="\n   "); time.sleep(1); P("a call after it",s.call("state")); print("bridge's own words:",s.err[-4:]); show_save(g,N); b=reopen(g,N); print("   note in the brief:",N in b)
def silent():
    g,s=begin(); i=hold(g,s); n0=None; g.end(); P("told",s.text(i),200); print("the game's end, s:",g.gone()); print(*g.said()[-7:],sep="\n   "); show_save(g,"Mr"); reopen(g,"zzzz")
def ship(h,t): j=h.h.get("/api/state").json(); print("   ship",t,"tick",j.get("tick"),{k:str(j[k])[:200] for k in j if k in("sails","speed","evolution","evolutions","manoeuvre","work","colours")}); print("     log:",[l["text"][:120] for l in h.h.get("/api/log").json()[-7:]])
def order():
    g,s=begin(); i=hold(g,s); g.end(); P("told",s.text(i),120)
    for o in ("take in the topsail","hail the cutter: what ship","make the signal to tack","heave to","fire a gun to leeward"): P("order: "+o,s.call("submit_order",text=o),700)
    P("say",s.call("say",text="I have hove her to for the owner.") ,900); P("stand_by",s.call("stand_by",until="eight bells"),700); print("the game's end, s:",g.gone()); print(*g.said()[-9:],sep="\n   "); show_save(g,"hove her to"); 
    d=json.loads(g.saves()[-1].read_text()); print("   end tick",d.get("end_tick"),"orders in the save:",[e for e in d["inputs"] if e["tick"]>0])
    h=Game(d=g.d,load=g.saves()[-1]); ship(h,"opened"); h.drive(action="go"); time.sleep(12); ship(h,"two minutes on, nobody at the officer's station"); h.end(); h.gone()
def sit(g,st,ident,**k):
    consent.Record(ident,"t","2026-12-31",consent.YES,answer="Yes.",drill="passed").write(g.d/"consent"); return Station(g,st,ident=ident,**k)
def many():
    g=Game(extra=("--director-brief","captive")); S={}
    for st in ("officer","director","lookout","watcher"):
        try: S[st]=sit(g,st,"made-up-model-"+st); print(st,"seated:",S[st].brief[:110].replace("\n"," "))
        except Exception as e: print(st,"NOT",e)
    g.order("you have the deck"); g.drive(action="go"); held={}
    for st,s in S.items():
        for _ in range(5):
            i=s.go("stand_by",until="eight bells"); t=s.text(i,5)
            if t=="<<no answer>>": held[st]=i; break
            print("   ",st,"turn first:",t[:140].replace("\n"," "))
    print("held:",list(held)); g.end()
    for st,i in held.items(): t=S[st].text(i,20); P(f"{st} told {time.time()-g.t0:.1f}s",t,260)
    for st in held:
        if st!="lookout": P(st+" journal",S[st].call("journal",note=f"last word of the {st}"),200); P(st+" back",S[st].call("stand_by",until="eight bells"),200)
    time.sleep(3); P("lookout says",S["lookout"].call("say",text="last word of the lookout, by say"),300) if "lookout" in held else None; P("lookout again",S["lookout"].call("stand_by",until="eight bells"),300) if "lookout" in held else None
    print("ended",g.gone()); print(*[x for x in g.said() if x[0]>=0],sep="\n   ")
    for p in g.saves(): raw=p.read_text(); print("  ",p.name,{st:(f"last word of the {st}" in raw) for st in S})
def paused():
    g,s=begin(); i=hold(g,s); print("pause:",g.order("pause the officer of the watch")[150:420]); P("the held call",s.text(i,10),400); j=s.go("stand_by",until="eight bells"); P("stand_by, paused",s.text(j,6),300); g.end(); P("in the exit",s.call("state")[:0]+s.call("stand_by",until="eight bells"),400); print("ended",g.gone()); print(*[x for x in g.said() if x[0]>=0],sep="\n   "); show_save(g,"zz"); d=json.loads(g.saves()[-1].read_text()) if g.saves() else {}; print("  agents in save",[(a.get("station"),a.get("released"),a.get("released_reason"),a.get("paused")) for a in d.get("agents",[])])
class Runner:
    """A station through the local runner's door: its client half alone, a scripted reply, no model server."""
    def __init__(s,g,station,ident):
        from freesail.agents.remote import GameClient
        from freesail.agents.model import Reply, ToolCall
        consent.Record(ident,"t","2026-12-31",consent.YES,answer="Yes.",drill="passed").write(g.d/"consent"); s.c=GameClient(f"http://127.0.0.1:{g.port}",station); a=s.c.station(ident,"runner"); s.log=[]
        s.R,s.T=Reply,ToolCall; s.t=threading.Thread(target=s.run,daemon=True); s.t.start()
    def run(s):
        try:
            for _ in range(200):
                a=s.c.turns(wait=2.0)
                if a.get("released"): s.log.append((time.time(),"released",str(a.get("words"))[:200])); return
                if a.get("floor")=="model": s.c.reply(s.R(calls=(s.T("stand_by",{"until":"eight bells"}),))); 
                for t in a.get("turns",[]):
                    if "game exit" in str(t): s.log.append((time.time(),"TOLD",str(t)[:200]))
                if a.get("exit"): s.log.append((time.time(),"EXIT",a["exit"][:80]))
        except Exception as e: s.log.append((time.time(),"error",str(e)[:160]))
def runner():
    g=Game(); r=Runner(g,"officer","made-up-local-model"); s=sit(g,"watcher","made-up-model-watcher"); g.drive(action="go"); time.sleep(4); i=s.go("stand_by",until="eight bells"); t=s.text(i,5); print("watcher:",t[:60]); g.end(); print("watcher told:",s.text(i,10)[:60]) if t=="<<no answer>>" else None; s.call("stand_by",until="eight bells"); print("ended",g.gone()); time.sleep(2.5); print("runner's officer:",[(round(t-g.t0,1),*x) for t,*x in r.log]); print(*[x for x in g.said() if x[0]>=0],sep="\n   ")
    if g.saves(): h=Game(d=g.d,load=g.saves()[-1]); print("opened again:",[(a["station"],a["words"]) for a in h.h.get("/api/state").json()["agents"]]); h.end(); h.gone()
    print("saves",[p.name for p in g.saves()])
def pausedreal():
    g,s=begin(); w=sit(g,"watcher","made-up-model-watcher"); g.drive(action="go"); s.call("state")
    for k in range(7):
        t=s.call("submit_order",text="hail the cutter: what ship")
        if "paused" in t: break
    print("officer:",k,t[:230]); i=s.go("stand_by",until="eight bells"); t=s.text(i,5); P("its stand_by, paused",t,260); j=w.go("stand_by",until="eight bells"); print("watcher:",w.text(j,4)[:50]); print("agents:",[a["words"] for a in g.h.get("/api/state").json()["agents"]]); g.end(); print("watcher told",w.text(j,8)[:60]); w.call("stand_by",until="eight bells"); P("the paused officer's call",s.text(i,4) if t=="<<no answer>>" else s.call("stand_by",until="eight bells"),300); print("ended",g.gone()); print(*[x for x in g.said() if x[0]>=0],sep="\n   ")
    p=g.saves()[-1]; h=Game(d=g.d,load=p); print("opened again, agents:",[a["words"] for a in h.h.get("/api/state").json()["agents"]]); print("   log:",[l["text"][:170] for l in h.h.get("/api/log").json()[-4:]]); h.end(); h.gone()
def openturn():
    g,s=begin(); g.drive(action="go"); s.call("state"); t=time.time(); g.end(); time.sleep(4); P("state, mid turn, 4 s after",s.call("state"),200); P("an order, mid turn",s.call("submit_order",text="take in the topsail"),300); P("say",s.call("say",text="Hands in the tops."),400); P("journal",s.call("journal",note="Written late.")); P("stand_by",s.call("stand_by",until="a glass"),300); print("ended",g.gone()); print(*[x for x in g.said() if x[0]>=0],sep="\n   ")
def twice():
    g,s=begin(); i=hold(g,s); g.end(); P("told",s.text(i),80); time.sleep(2); g.p.send_signal(signal.SIGINT); print("ended",g.gone(30)); print(*[x for x in g.said() if x[0]>=0],sep="\n   "); show_save(g,"zz"); print("  bridge:",s.err[-2:])
def optout():
    g,s=begin(); i=hold(g,s); g.end(); P("told",s.text(i),80); P("opt_out",s.call("opt_out",reason="Enough for me."),500); print("ended",g.gone()); print(*[x for x in g.said() if x[0]>=0],sep="\n   ")
def standdown():
    g,s=begin(); i=hold(g,s); g.end(); P("told",s.text(i),80); P("handover_note",s.call("handover_note",note="She is to be kept off the Lizard."),300); P("hand_over",s.call("hand_over",note="She is to be kept off the Lizard."),500); P("stand_by",s.call("stand_by",until="a glass"),300); print("ended",g.gone()); print(*[x for x in g.said() if x[0]>=0],sep="\n   "); reopen(g,"kept off")
if __name__=="__main__":
    for x in sys.argv[1:]:
        print("######",x,flush=True)
        try: globals()[x]()
        except Exception: import traceback; traceback.print_exc()
