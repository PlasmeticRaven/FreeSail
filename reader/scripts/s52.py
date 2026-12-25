"""Package 148's line at 7415622a. usage: s52.py <who> <line>   who: captain|officer|officerdeck ; a sleeping player's line, by checkpoint, transcripts and acts, a minute on and after a second sleep"""
import sys,json,copy,tempfile,pathlib
import s51
from s51 import *
from freesail.agents.seat import seat_player
def main(who,line):
    w=enc(120); w.needs.listen(lambda *_:None)
    d=Driver(w); d.hold()
    if who=="officerdeck": print(d.submit("you have the deck").text[:80])
    if who!="captain": seat_player(w,"officer","browser")
    w.run(3700); s=d.submit("sleep"); w.run(60); b=him(w); v=next(v for v in w.vessels.vessels if v.name=="Renard")
    l=line if line!="KEY" else f'standing order "x": at sunset then chase {sail_keys.key_of(w,v.id)}'
    n=len(w.inputs); a=d.submit(l)
    print("==",who,line,"|",s.text[:40],b,"| said",a.kind,"|",a.text[:140],"| inputs",[{k:str(x)[:70] for k,x in i.items()} for i in w.inputs[n:]],"| now",him(w),"| intent",str(getattr(w.ship,"extra",{}).get("chase"))[:60],flush=True)
    for tag in ("a minute on","after a second sleep"):
        if tag!="a minute on":
            w.run(1800); print("   ",d.submit("sleep").text[:70]); w.run(120); d.submit(l); w.run(30); d.submit("how am i")
        w.run(60); p=pathlib.Path(tempfile.mkdtemp()); replay.save_to_file(w,p/"g.json"); data=json.loads((p/"g.json").read_text()); A=whole(w)
        for road in ("checkpoint","transcript","acts"):
            if road=="checkpoint": g,r=replay.load_report(p/"g.json",ship_factory); how=r.how
            else: g=replay.replay(copy.deepcopy(data),ship_factory,road=road); how=""
            B=whole(g); df=[k for k in sorted(set(A)|set(B)) if A.get(k,"-")!=B.get(k,"-")]
            print("  ",tag,road,how,"| log",g.log.digest()==w.log.digest(),"| him",him(g)==him(w),him(g),"| marks",[i.get("not_had") for i in g.inputs]==[i.get("not_had") for i in w.inputs],"| save differs",len(df),[(k,str(A.get(k,"-"))[:40],str(B.get(k,"-"))[:40]) for k in df[:3]],flush=True)
main(*sys.argv[1:])
