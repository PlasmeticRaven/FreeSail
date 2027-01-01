"""Carried fault 605 as the owner meets it: the game's own server (`python -m freesail --no-browser`) on a terminal, played by the page's own calls,
and stopped by a Ctrl-C (SIGINT to the server started here, and to no other). exit605.py SCENE ... ; run in the tree to be tried. Plays and prints."""
import os,sys,pty,re,json,time,signal,subprocess,tempfile,threading,urllib.request,hashlib,glob
P=[int(os.environ.get("PORT","8711"))]
class Srv:
    def __init__(s,home=None,args=(),pre=""):
        s.home=home or tempfile.mkdtemp(prefix="ex605"); s.port=P[0]; P[0]+=1; m,t=pty.openpty(); s.out=b""
        open(s.home+"/settings.yaml","a").close(); os.environ.pop("FREESAIL_SETTINGS",None)
        cmd=f"{pre} exec {sys.executable} -u -m freesail --no-browser --settings {s.home}/settings.yaml --port {s.port} "+" ".join(args)
        s.p=subprocess.Popen(["bash","-c","ulimit -v 6000000; "+cmd],stdin=t,stdout=t,stderr=t,env=dict(os.environ,HOME=s.home,PYTHONPATH=os.getcwd()),start_new_session=True); os.close(t)
        def rd():
            while 1:
                try: d=os.read(m,65536)
                except OSError: return
                if not d: return
                s.out+=d
        threading.Thread(target=rd,daemon=True).start()
        for _ in range(240):
            try: page=urllib.request.urlopen(f"http://127.0.0.1:{s.port}/",timeout=5).read().decode(); break
            except Exception: time.sleep(.25)
        import freesail.ui.guard as G; s.hdr=G.MARK_HEADER; s.tok=""
        pages=page+"".join(urllib.request.urlopen(f"http://127.0.0.1:{s.port}"+u).read().decode() for u in re.findall(r'src="(/[^"]+\.js)"',page)[:0])
        k=re.search(r'name="([^"]*mark[^"]*)"\s+content="([^"]+)"',page) or re.search(r'content="([^"]{20,})"()',page); s.tok=(k.group(2) or k.group(1)) if k else ""; s.boot=len(s.out)
    def call(s,path,body=None,t=900):
        r=urllib.request.Request(f"http://127.0.0.1:{s.port}{path}",data=None if body is None else json.dumps(body).encode(),headers={"Content-Type":"application/json",s.hdr:s.tok,"Origin":f"http://127.0.0.1:{s.port}"})
        try: return json.loads(urllib.request.urlopen(r,timeout=t).read())
        except urllib.error.HTTPError as e: return {"HTTP":e.code,"said":e.read().decode()[:300]}
    def start(s,sc="data/scenarios/tender.yaml"): r=s.call("/api/harbour/start",{"scenario":sc}); print("   started:",str(r)[:110]); s.call("/api/driver",{"action":"hold"}); return r
    def tick(s,n): s.call("/api/driver",{"action":"tick","value":n})
    def order(s,t): r=s.call("/api/order",{"text":t}); print("   order:",t,"->",str(r.get("text",r))[:160])
    def now(s): r=s.call("/api/state"); return r.get("tick",r.get("clock",{}) if isinstance(r,dict) else None)
    def saves(s): return {os.path.relpath(f,s.home):hashlib.md5(open(f,"rb").read()).hexdigest()[:8] for f in sorted(glob.glob(s.home+"/**/*",recursive=True)) if os.path.isfile(f) and "settings" not in f and "/consent" not in f}
    def ctrlc(s,n=1,gap=.3,wait=90):
        t=time.time()
        for i in range(n):
            if s.p.poll() is None: os.kill(s.p.pid,signal.SIGINT)
            if i<n-1: time.sleep(gap)
        try: c=s.p.wait(wait)
        except subprocess.TimeoutExpired: c="STILL RUNNING"; s.p.kill()
        time.sleep(.3); print(f"   Ctrl-C x{n}: ended with {c} in {time.time()-t:.1f} s; the console says:"); print("      |",s.out[s.boot:].decode(errors="replace").replace("\r","").strip().replace("\n","\n      | ")[:1500] or "(nothing)")
def roads(path):
    from freesail.core import replay; from freesail.api.session import ship_factory
    c,r=replay.load_report(path,ship_factory); d=replay.load_file(path); print("   opens:",r.how,"tick",c.clock.tick,c.log.digest()[:16],"| end_tick",d["end_tick"])
    for road in (replay.BY_TRANSCRIPT,replay.BY_ACTS):
        try: x=replay.replay(d,ship_factory,road=road); print("        ",road,"tick",x.clock.tick,x.log.digest()[:16])
        except Exception as e: print("        ",road,type(e).__name__,str(e)[:200])
def J(s): return [os.path.join(s.home,f) for f in s.saves() if f.endswith(".json") and "ckpt" not in f and "checkpoint" not in f]
if __name__=="__main__":
  for c in sys.argv[1:]:
    print("==",c)
    if c=="hour":
        s=Srv(); s.start(); s.order("weigh anchor"); s.tick(1800); s.order("set plain sail"); s.tick(1800); s.ctrlc(); print("   files",s.saves()); [roads(f) for f in J(s)]
        t=Srv(s.home,("--load",J(s)[0])) if J(s) else None
        if t: print("   the server opens it:",str(t.call("/api/state"))[:200]); print("   and a Ctrl-C with nothing played since:"); b=t.saves(); t.ctrlc(); print("   files the same",t.saves()==b)
    if c=="harbour": s=Srv(); s.ctrlc(); print("   files",s.saves())
    if c=="begun": s=Srv(); s.start(); s.ctrlc(); print("   files",s.saves())
    if c=="ordered": s=Srv(); s.start(); s.order("weigh anchor"); s.ctrlc(); print("   files",s.saves())
    if c=="saved":
        s=Srv(); s.start(); s.tick(600); s.order("save evening"); b=s.saves(); s.ctrlc(); print("   files the same",s.saves()==b,s.saves())
        s=Srv(); s.start(); s.tick(600); s.order("save evening"); b=s.saves(); s.tick(300); s.ctrlc(); a=s.saves(); print("   played on: the owner's untouched",all(a.get(k)==v for k,v in b.items()),a); [roads(f) for f in J(s)[-1:]]
    if c=="twice":
        for g in (0,.05,.3,1): s=Srv(); s.start(); s.tick(3600); print("  gap",g); s.ctrlc(2,g); print("   files",s.saves()); [roads(f) for f in J(s)[:1]] if g in(0,.05) else None
        s=Srv(); s.start(); s.tick(3600); print("  five in a second"); s.ctrlc(5,.2); print("   files",s.saves())
    if c=="during":
        for g in (0,.03,.1,.3):
            s=Srv(); s.start(); s.tick(3600); b=s.saves(); threading.Thread(target=lambda:s.order("save evening"),daemon=True).start(); time.sleep(g); print("  gap",g); s.ctrlc(); print("   files",s.saves())
            for f in J(s):
                try: json.load(open(f)); print("   whole:",os.path.basename(f))
                except Exception as e: print("   SPOILT",f,e)
    if c=="names":
        s=Srv(); s.start(); s.tick(600); s.ctrlc(); b=s.saves(); t=Srv(s.home); t.start(); t.order("weigh anchor"); t.tick(600); t.ctrlc(); a=t.saves(); print("   another game of the same seed and tick: the first untouched",all(a.get(k)==v for k,v in b.items()),a)
        t=Srv(s.home); t.start(); t.tick(600); t.ctrlc(); print("   the same game again:",t.saves())
    if c=="cannot":
        s=Srv(); open(s.home+"/afile","w").write("x"); s.ctrlc()
        for what,args,pre in (("the saves folder is a file",("--saves",s.home+"/afile"),""),("a full disk (no file may pass 20 KB)",(),"ulimit -f 20;"),("the saves folder under a file",("--saves",s.home+"/afile/saves"),"")):
            t=Srv(None,args,pre); print("  ",what); t.start(); t.tick(600); t.ctrlc(); print("   files",t.saves())
    if c=="running":
        s=Srv(); s.start(); s.call("/api/driver",{"action":"speed","value":60}); s.call("/api/driver",{"action":"go"}); time.sleep(8); s.ctrlc(); print("   files",s.saves()); [roads(f) for f in J(s)]
    if c=="ticking":
        s=Srv(); s.start(); s.tick(60); threading.Thread(target=lambda:s.tick(7200),daemon=True).start(); time.sleep(2); print("   in the middle of `tick 7200`"); s.ctrlc(wait=150); print("   files",s.saves()); [roads(f) for f in J(s)]
    if c=="takenup":
        s=Srv(); s.start(); s.tick(600); s.order("save evening"); s.ctrlc(); b=s.saves(); f=J(s)[0]
        t=Srv(s.home,("--load",f)); t.call("/api/driver",{"action":"hold"}); t.tick(600); t.ctrlc(); a=t.saves(); print("   the save taken up untouched",all(a.get(k)==v for k,v in b.items()),a); [roads(x) for x in J(t) if os.path.relpath(x,t.home) not in b]
    if c=="term":
        for sig in ("SIGTERM","SIGHUP"):
            s=Srv(); s.start(); s.tick(600); os.kill(s.p.pid,getattr(signal,sig)); print("  ",sig,"ended with",s.p.wait(60)); print("   says",s.out[s.boot:].decode(errors="replace").strip() or "(nothing)","| files",s.saves())
    if c=="twicetick":
        for n,k in ((7200,2),(30000,2)):
            s=Srv(); s.start(); s.tick(60); threading.Thread(target=lambda:s.tick(n),daemon=True).start(); time.sleep(2); print("   in the middle of tick",n); s.ctrlc(k,3,wait=200); print("   files",s.saves())
    if c=="tickonce":
        s=Srv(); s.start(); s.tick(60); threading.Thread(target=lambda:s.tick(7200),daemon=True).start(); time.sleep(2); s.ctrlc(wait=200); print("   files",s.saves())
    if c=="fast":
        for g in (.02,.05,.05,.08): s=Srv(); s.start(); s.tick(600); s.ctrlc(2,g); print("   files",list(s.saves()))
    if c=="full": t=Srv(None,(),"ulimit -f 1;"); t.start(); t.tick(600); t.ctrlc(); print("   files",t.saves())
    if c=="ended":
        s=Srv(); s.start(); s.tick(600); print("   end:",str(s.call("/api/harbour/end",{}))[:300]); print("   end, told to lose it:",str(s.call("/api/harbour/end",{"lose_unsaved":True}))[:200]); s.ctrlc(); print("   files",s.saves())
    if c=="flag":
        s=Srv(None,("--scenario","data/scenarios/first-action.yaml")); s.call("/api/driver",{"action":"hold"}); s.tick(900); s.ctrlc(); print("   files",s.saves()); [roads(f) for f in J(s)]
    if c=="zero":
        s=Srv(); s.start(); s.order("weigh anchor"); s.order("set plain sail"); r=s.call("/api/harbour/end",{}); print("   the page's own ending says:",str(r)[:300])
