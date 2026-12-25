"""Fault 353, questions 2 and 3: each reading asked by a model without the deck and by a player
without it at the same seat, place by place; and the whole game before and after.
usage: p37b.py <place>"""
import json, os, sys
from tests.test_crews import hove_to_world
from tests.test_director import seat_officer
from freesail.agents.fake import Reply
from freesail.agents import tools as T
from freesail.agents.seat import seat_player
from freesail.orders.vocabulary import load_vocabulary
from freesail.world import knowledge as K
O="officer of the watch"; v=load_vocabulary(); place=sys.argv[1]
ASK=[r for r in v.readings if "<" not in v.readings[r]]+["the bearing of the Lizard","the bearing by the chart of the Lizard","the distance to the Lizard","where is the captain","where is Mr Pearce","where is ushant",
 "the fore topsail","the main topmast","sightings","reckoning","what is the reckoning","ask the master the reckoning","wind"]
MORE=[p for p,x in v.phrase_to_verb.items() if x not in v.readings]+["muster","the muster","muster the hands","show the officer's journal","the catch","the places ashore"]
def make(who):
    w=hove_to_world()
    if who=="player": s=seat_player(w,O); do=lambda t: s.submit(t).text
    else: s=seat_officer(w,[Reply()]); do=lambda t: str(T.call(w,O,"submit_order",{"text":t}))
    w.run(1)
    person=w.stations.holder(O)
    if place in("gunroom","hold","cabin"): do(f"go to the {place}"); w.run(200)
    if place=="masthead": do("go to the masthead"); w.run(400)
    if place=="asleep":
        do("go to the gunroom"); w.run(200)
        w.needs.take_in_hand(person).asleep="below"
    if place=="boat":
        import freesail.world.hearing as H
        real=H.spot_of; H.spot_of=lambda world,p: ("boat","own") if getattr(p,"name","")==person.name else real(world,p)
    assert not (s.agent.has_deck if who!="player" else s.agent.deck)
    return w,s,do,person
def flat(x,p="",o=None):
    o={} if o is None else o
    if isinstance(x,dict):
        for k,y in x.items(): flat(y,p+"/"+str(k),o)
    elif isinstance(x,list):
        for i,y in enumerate(x): flat(y,p+"/"+str(i),o)
    else: o[p]=x
    return o
def forked(fn):
    r,wr=os.pipe(); pid=os.fork()
    if pid==0:
        os.close(r)
        try: x=fn()
        except BaseException as e: x={"exc":f"{type(e).__name__}: {e}"}
        os.write(wr,json.dumps(x,default=str).encode()); os._exit(0)
    os.close(wr); b=b""
    while (c:=os.read(r,65536)): b+=c
    os.close(r); os.waitpid(pid,0); return json.loads(b)
def ask(M,t,deep=False):
    w,s,do,person=M
    def f():
        before=flat(json.loads(json.dumps(w.save(),default=str))) if deep else {}
        n=len(w.log); a=do(t)
        after=flat(json.loads(json.dumps(w.save(),default=str))) if deep else {}
        ch=sorted({k for k in set(before)|set(after) if before.get(k,"-")!=after.get(k,"-")})
        return {"a":a,"log":[(e.kind,e.actor) for e in w.log.all()[n:]],"ch":ch,"asleep":bool(K.is_asleep(w,person)),"deck":bool(getattr(s.agent,"has_deck",False))}
    return forked(f)
if __name__=="__main__":
    M,P=make("model"),make("player")
    print("==",place,"| senses:",K.senses_of(M[0],M[3]).words(),"/",K.senses_of(P[0],P[3]).words())
    diff=ref=else_=0; logs={}; chs={}
    for i,t in enumerate(ASK):
        a,b=ask(M,t,deep=i%6==0),ask(P,t)
        logs[str(a.get("log"))]=logs.get(str(a.get("log")),0)+1
        for c in a.get("ch",[]):
            c="/".join("#" if q.isdigit() else q for q in c.split("/")); chs[c]=chs.get(c,0)+1
        else_+= "to be had" in str(a.get("a"))
        if "has not the deck" in str(a.get("a")): ref+=1; print("  REFUSED:",t)
        if a.get("a")!=b.get("a"):
            diff+=1
            if diff<=12: print("  DIFFERS:",t,"\n     model :",str(a.get("a",a))[:230],"\n     player:",str(b.get("a",b))[:230])
        if a.get("deck") : print("  DECK by",t)
    print("asked",len(ASK),"differ",diff,"refused",ref,"told where to be had",else_); print("  log lines:",logs); print("  changed in the save:",dict(sorted(chs.items(),key=lambda x:-x[1])))
    if place=="deck":
        # whatever its row says: what the game answers as a query
        w,s,do,person=M; q=[]
        for t in MORE:
            def f():
                try: return {"k":w.ship.handle_order(t)[0]}
                except Exception as e: return {"k":""}
            if T.is_muster(t) or forked(f).get("k","").startswith("query."):
                a,b=ask(M,t),ask(P,t); q.append(t)
                print("  OTHER QUERY:",t,"| model:",a["a"][:70].replace("\n"," "),"| player:",b["a"][:70].replace("\n"," "))
