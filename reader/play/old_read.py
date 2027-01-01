"""The trunk's saves (old_make.py) opened here: old_read.py DIR. By the checkpoint, by the game's own opening without one, and by each replay; then each boat that had no file is taken."""
import os,sys,json,glob,shutil,tempfile; sys.path.insert(0,os.getcwd()); sys.path.insert(0,"reader/play")
from freesail.core import replay; from freesail.api.session import ship_factory
D=sys.argv[1]; I=json.load(open(D+"/index.js")); only=sys.argv[2:] ; seen={}
def once(k,t):
    if seen.get(k)!=t: print("       ",k,":",t); seen[k]=t
for n,x in I.items():
    if only and not any(o in n for o in only): continue
    p=f"{D}/{n}.json"; w,r=replay.load_report(p,ship_factory); g=[t for t in r.words if "every boat" in t]; same=w.clock.tick==x["tick"] and w.log.digest()[:16]==x["digest"]
    w.run(1200); on=[len(w.log),w.log.digest()[:16]]
    print(f"== {n}: {r.how}, {'same' if same else 'PARTS'}; twenty minutes on {'same' if on==x['on'] else 'PARTS '+str((on,x['on']))}; the line {len(g)} time(s); said there: {x['said'][-1][2][:70] if x['said'] and x['said'][-1][1] else 'taken'}"); once("words",r.words)
    w2,_=replay.load_report(p,ship_factory); q=tempfile.mkdtemp()+"/again.json"; replay.save_to_file(w2,q); w3,r3=replay.load_report(q,ship_factory); print("    saved here and opened again: the line",len([t for t in r3.words if "every boat" in t]),"| tick",w3.clock.tick==x["tick"],w3.log.digest()[:16]==x["digest"])
    b=tempfile.mkdtemp()+"/bare.json"; shutil.copy(p,b)
    try: v,rv=replay.load_report(b,ship_factory); print("    without its checkpoint:",rv.how,"tick",v.clock.tick,"same" if v.log.digest()[:16]==x["digest"] else "PARTS"); once("bare words",rv.words)
    except Exception as e: print("    without its checkpoint:",type(e).__name__); once("bare refusal",str(e)[:900])
    for road in (replay.BY_TRANSCRIPT,replay.BY_ACTS):
        try: v=replay.replay(replay.load_file(p),ship_factory,road=road); print("     by",road,"tick",v.clock.tick,"same" if v.log.digest()[:16]==x["digest"] else "PARTS")
        except Exception as e: print("     by",road,type(e).__name__); once("replay "+road,str(e)[:400])
    sys.stdout.flush()
