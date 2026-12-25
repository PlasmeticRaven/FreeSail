"""Both sides of the join at once: the Renard, whose captain's orders carry `not_had`, lost in the replay of a save in which she lived on. usage: s53.py <dir made by s51 make> <tick she sinks>"""
import sys,json,pathlib,tempfile
from freesail.core import replay
from freesail.core.world import World
from freesail.api.session import ship_factory
src=pathlib.Path(sys.argv[1]); SUNK=int(sys.argv[2]); whole=World._second
def down(self):
    whole(self)
    if self.is_followed and self.clock.tick==SUNK and (v:=self.vessels.find("Renard")): v.done=True
def marks(d):
    acts=lambda a:[(e["tick"],e.get("ship"),e["station"],e["order"]["order"],e["order"].get("not_had")) for e in a if "order" in e]
    return [(e["tick"],e.get("order"),e.get("not_had")) for e in d["inputs"] if "order" in e], acts(d["station_acts"]), acts([a for b in d.get("left_out") or [] for a in b.get("station_acts") or []])
D=json.loads((src/"g.json").read_text()); i0,a0,_=marks(D); print("save: orders",len(i0),"acts",len(a0),"marked",sum(bool(x[-1]) for x in i0),sum(bool(x[-1]) for x in a0),"end",D.get("tick"))
def load(d,road):
    b={"name":"another","rules":"0000aaaa1111bbbb"} if road=="acts" else d["build"]; p=pathlib.Path(tempfile.mkdtemp())/"g.json"; p.write_text(json.dumps(d|{"build":b,"builds":[b]})); return replay.load_report(p,ship_factory)
for road in ("transcript","acts"):
    World._second=down
    g,r=load(D,road); print("==",road,r.road,[x[:420] for x in r.words]); g.run(30); s=json.loads(json.dumps(g.save())); i,a,l=marks(s)
    print("   saved again: inputs the same",i==i0,"| acts the same",a==a0,len(a),"| in her left-out part",len(l),"marked",sum(bool(x[-1]) for x in l),"| all acts kept",sorted(map(str,a+l))==sorted(map(str,a0)) or (len(a0),len(a),len(l)))
    for by in ("transcript","acts"):
        h,q=load(s,by); print("   again by",by,"log same",h.log.digest()==g.log.digest(),"marks same",marks(json.loads(json.dumps(h.save())))==(i,a,l),[x[:160] for x in q.words[1:]])
