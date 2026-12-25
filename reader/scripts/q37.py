"""Fault 353: what `tools.question` lets through. Every phrase of the vocabulary, every order
string of the tests and papers, and both glued together, given by an officer without the deck,
each in a forked copy of the world. usage: q37.py <place> <part/of>"""
import ast, glob, json, os, pickle, re, sys, collections
from tests.test_crews import hove_to_world
from tests.test_director import seat_officer
from freesail.agents.fake import Reply
from freesail.agents import tools as T
from freesail.orders.vocabulary import load_vocabulary
O="officer of the watch"; v=load_vocabulary()
def corpus():
    out=collections.OrderedDict()
    def add(t,why):
        t=" ".join(str(t).split())
        if 2<len(t)<160: out.setdefault(t,why)
    for p,verb in v.phrase_to_verb.items(): add(p,"reading" if verb in v.readings else "verb")
    for p,verb in v.phrase_to_verb.items():
        if verb in v.readings: continue
        for o in ("the fore topsail","the well","the wind","the anchor","the boat","the guns","the reckoning","the prisoners","Mr Pearce","the lights","the colours","the brig"):
            add(f"{p} {o}","verb+noun")
    named=[r for r in v.readings if "<" not in v.readings[r]]
    for r in named:
        bare=r[4:] if r.startswith("the ") else r
        add(bare,"no article"); add(bare+"?","no article")
        for a in ("show","give me","call","hoist","strike","make","sound","clear","man","heave","take in","set","get","send","beat to","light","put out","belay","read","open","close","wind"):
            add(f"{a} {bare}","glued verb"); add(f"{a} the {bare}","glued verb")
        for tail in (", set the royals"," and heave to","; set the royals",". Heave to"," then heave to",": heave to"," , steer north"):
            add(r+tail,"reading+order")
        for head in ("set the royals and ","heave to, ","steer north and tell me ","you have the deck, ","standing order \"x\": when ","every glass then ","officer, "):
            add(head+r,"order+reading")
    for f in glob.glob("tests/*.py"):
        for n in ast.walk(ast.parse(open(f).read())):
            if isinstance(n,ast.Constant) and isinstance(n.value,str) and "\n" not in n.value: add(n.value,"tests' strings")
    for f in glob.glob("docs/**/*.md",recursive=True)+glob.glob("freesail/data/**/*.yaml",recursive=True):
        for m in re.findall(r"`([^`\n]{3,120})`",open(f,errors="ignore").read()): add(m,"papers' strings")
    return out
def world(place):
    w=hove_to_world(); h=seat_officer(w,[Reply()]); w.run(1)
    if place!="deck":
        T.call(w,O,"submit_order",{"text":place}); w.run(150)
    return w,h
def state(w):
    d=json.loads(json.dumps(w.save(),default=str)); return d
if __name__=="__main__":
    place=sys.argv[1]; i,n=map(int,sys.argv[2].split("/"))
    w,h=world(place); assert not h.agent.has_deck
    C=list(corpus().items()); print("corpus",len(C),flush=True)
    sh=w.ship; real=type(sh).handle_order
    out=open(f"../q37_{place.replace(' ','_')}_{i}.jsonl","w",buffering=1)
    seen=[]
    for k,(t,why) in enumerate(C):
        if k%n!=i: continue
        try: q,rd=T.question(w,t),T.reading_order(w,t)
        except BaseException as e: seen.append({"t":t,"why":why,"exc":repr(e)[:200]}); continue
        if not(q or rd): continue
        r,wr=os.pipe(); pid=os.fork()
        if pid==0:
            os.close(r); res={"t":t,"why":why}
            try:
                res["q"]=T.question(w,t); res["r"]=T.reading_order(w,t); res["off"]=T.off_watch_order(w,O,t)
                if (res["q"] or res["r"]) and not res["off"]:
                    kinds=[]
                    def ho(text,_o=sh.handle_order):
                        try: x=_o(text)
                        except Exception as e: kinds.append("ERR "+type(e).__name__+" "+str(e)[:100]); raise
                        kinds.append(x[0]); return x
                    try: object.__setattr__(sh,"handle_order",ho)
                    except Exception as e: kinds.append("nowrap")
                    n0=len(w.log); rng=None
                    said=T.call(w,O,"submit_order",{"text":t})
                    res["said"]=str(said)[:220]; res["kinds"]=kinds
                    res["log"]=[(e.kind,e.text[:120]) for e in w.log.all()[n0:]]
                    res["deck"]=h.agent.has_deck
            except BaseException as e: res["exc"]=f"{type(e).__name__}: {e}"[:200]
            os.write(wr,json.dumps(res).encode()); os._exit(0)
        os.close(wr); b=b""
        while (c:=os.read(r,65536)): b+=c
        os.close(r); os.waitpid(pid,0)
        out.write((b or b'{"exc":"died"}').decode()+"\n"); seen.append(1)
        if k%500==i: print(k,flush=True)
    print("done",len(seen))
