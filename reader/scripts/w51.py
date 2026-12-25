"""(c): after a guess, is the whole game what it is after a made-up name? One sea, forked: `Renard` (there, in
sight, her name not had) and `Qwerty` (no ship), walked object by object. usage: w51.py <master|lookout|officer|captain> <model|page|prompt> [asleep]"""
import os, re, types, enum, datetime, hashlib
from s51 import *
from freesail.agents import agent as A, tools as T
from freesail.agents.seat import seat_player
FORMS=["chase the {}","give chase to the {}","make out the {}","take a bearing of the {}","what is the bearing of the {}","the bearing of the {}","hail the {}: what ship is that?","say to the {}: heave to","send the boat to the {}","keep station two cables astern of the {}","lay her aboard: the {}","engage the {}","fire a gun at the {}","take possession of the {}","take command of the {}","pull for the {}","come alongside the {}","put the glass on the {}","where is the {}","the distance to the {}",'standing order "z": at sunset then chase the {}',"take a fix by the {} and the Lizard","tell the captain: the {} is near","chase {}"]
SKIP=("freesail.world.chart","freesail.world.coast","threading","_thread","logging","weakref")
def walk(root):
    seen={}; out={}; stack=[("",root)]
    while stack:
        p,x=stack.pop()
        if x is None or isinstance(x,(bool,int,float,complex,bytes,datetime.datetime,datetime.date,datetime.timedelta,enum.Enum)): out[p]=repr(x); continue
        if isinstance(x,str): out[p]=re.sub("qwerty","renard",x,flags=re.I).lower(); continue
        if isinstance(x,(type,types.FunctionType,types.BuiltinFunctionType,types.ModuleType,types.MethodType)): out[p]="fn"; continue
        if type(x).__module__.startswith(SKIP): out[p]=type(x).__name__; continue
        if id(x) in seen: out[p]="@"+seen[id(x)]; continue
        seen[id(x)]=p; KEEP.append(x)
        if isinstance(x,dict):
            for k,v in list(x.items()):
                kk=re.sub("qwerty","renard",k,flags=re.I).lower() if isinstance(k,str) else (repr(k) if isinstance(k,(int,float,tuple,enum.Enum)) and "0x" not in repr(k) else type(k).__name__); stack.append((p+"/"+kk,v))
        elif isinstance(x,(list,tuple)) or type(x).__name__=="deque": stack+=[(f"{p}/{i}",v) for i,v in enumerate(x)]
        elif isinstance(x,(set,frozenset)): out[p]=str(sorted(re.sub("qwerty","renard",str(v),flags=re.I) for v in x if "0x" not in str(v)))
        else:
            d=dict(getattr(x,"__dict__",{}) or {})
            for c in type(x).__mro__:
                for s in (getattr(c,"__slots__",()) or ()) if not isinstance(getattr(c,"__slots__",()),str) else (): 
                    if hasattr(x,s): d.setdefault(s,getattr(x,s))
            if not d: out[p]=type(x).__name__+("" if "0x" in repr(x) else repr(x)[:200])
            stack+=[(p+"."+str(k),v) for k,v in d.items()]
    return out
KEEP=[]
def main(st,door,asleep=False):
    w=enc(600); w.needs.listen(lambda *_:None)
    name={"officer":"officer of the watch"}.get(st,st)
    if door=="model": h=seated(w.first_hull,getattr(A,st),"m",[],every=3600)
    elif st!="captain": seat_player(w,st,"browser")
    d=Driver(w); d.hold(); buf=io.StringIO(); c=Console(w,out=buf); w.run(61)
    if asleep: w.run(3700); print(d.submit("sleep").text[:60]); w.run(30)
    v=next(v for v in w.vessels.vessels if v.name=="Renard"); print(st,door,"| in sight",v.name in str([x.name for x in w.vessels.vessels]),"| name had",sail_keys.name_known(w,v))
    def give(line,after):
        r,wr=os.pipe(); pid=os.fork()
        if pid==0:
            os.close(r)
            try:
                if door=="model": a=str(T.call(w,name,"submit_order",{"text":line}))
                elif door=="page": a=d.submit(line).text
                else: c.handle_line(line); a=buf.getvalue()
                if after: w.run(after)
                o=walk(w); o["ANSWER"]=re.sub("qwerty","renard",a,flags=re.I).lower(); o["DOOR"]=str(len(walk(d.__dict__ if 0 else {})))
                b=json.dumps(o).encode()
            except BaseException as e: b=json.dumps({"EXC":repr(e)}).encode()
            with os.fdopen(wr,"wb") as f: f.write(b)
            os._exit(0)
        os.close(wr)
        with os.fdopen(r,"rb") as f: b=f.read()
        os.waitpid(pid,0); return json.loads(b)
    ctrl=[k for k,x in give("chase the Qwerty",0).items()]; print("objects walked",len(ctrl)); X,Y=give("chase the Qwerty",0),give("chase the Qwerty",0); noise={k for k in set(X)|set(Y) if X.get(k)!=Y.get(k)}; print("noise of the walk itself",len(noise),sorted(noise)[:4])
    n=bad=0
    for f in FORMS:
        for after in (0,61):
            a,b=give(f.format("Renard"),after),give(f.format("Qwerty"),after); n+=1
            df=sorted(k for k in set(a)|set(b) if a.get(k)!=b.get(k) and k not in noise); real=[k for k in df if "not_had" not in k and "_readings_view._cache" not in k]
            if real: bad+=1; print("  DIFFERS:",f,after,len(real),[(k[-90:],str(a.get(k))[:120],str(b.get(k))[:120]) for k in real[:4]])
    print("pairs",n,"differ",bad,flush=True)
main(sys.argv[1],sys.argv[2],len(sys.argv)>3)
