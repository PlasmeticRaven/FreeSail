from s29 import *
import s29
d=json.loads(Path(sys.argv[1]).joinpath("heard.json").read_text()); A=json.loads(Path(sys.argv[1]).joinpath("heard.shape").read_text())
B={"name":"another","rules":"0000aaaa1111bbbb"}
def ld(dd,b=None):
    q=Path(tempfile.mkdtemp())/"h.json"; q.write_text(json.dumps(dd|({"build":b,"builds":[b]} if b else {}))); return replay.load_report(q,ship_factory)
g,r=ld(d,B); S=json.loads(json.dumps(shape(g))); k=next(iter(A["books"])); a=A["books"][k]; b=S["books"][k]
print("road",r.road,len(a),len(b)); print("only in the replay:",[x for x in b if x not in a]); print("only in play:",[x for x in a if x not in b])
d2=json.loads(json.dumps(g.save())); g2,r2=ld(d2); print("2nd by",r2.road,"log same",g2.log.digest()==g.log.digest(),[x[:200] for x in r2.words[1:]]); firstlog(g,g2)
g3=replay.replay(json.loads(json.dumps(d2)),ship_factory,road=replay.BY_ACTS); print("2nd by its acts: log same",g3.log.digest()==g.log.digest())
def firstp(w,g): firstlog(w,g)
