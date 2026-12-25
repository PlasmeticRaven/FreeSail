import sys,os; sys.path[:0]=[".","tests","tools"]
import tests.test_chart_audit as TA, pathlib, tempfile, yaml, subprocess
A=TA.A; c=A.load_chart(A.CHART_NAME); tide=A.T.load_tide(); known=A.load_known()
def k(chart,folder): a=A.Audit(); A.check_berths(a,chart,tide,folder); return a
def show(n,a): print(n,[(f.key,f.words[-150:]) for f in a.findings],"| unlisted",[f.key for f in A.unlisted(a,known)],"over",[f.key for f in A.over_ceiling(a,known)],flush=True)
t=pathlib.Path(tempfile.mkdtemp())
def folder(pid,text=None,edit=None):
    d=pathlib.Path(tempfile.mkdtemp()); s=text or (A.PORTS_DIR/(pid+".yaml")).read_text(encoding="utf-8")
    if edit: y=yaml.safe_load(s); edit(y); s=yaml.safe_dump(y,allow_unicode=True)
    (d/(pid+".yaml")).write_text(s,encoding="utf-8"); return d
old=subprocess.run(["git","show","7733e3d0:data/ports/st-malo.yaml"],capture_output=True,text=True).stdout
f=folder("st-malo",old); show("St Malo as she was, (k):",k(c,f)); a=A.Audit(); A.check_ports(a,c,A.Water(c),f) if False else None
show("St Malo now:",k(c,folder("st-malo")))
# a berth shut and one open, mine: Plymouth's and Cadiz's way out raised
from freesail.world.ports import load_port
for pid in ("falmouth","portsmouth","lisbon"):
    p=load_port(A.PORTS_DIR/(pid+".yaml"),c); x,y=p.anchorage.position,p.outer_road.position; m=p.mooring.position
    print(pid,"mooring",m,"anch",x,"outer",y)
    show("  open",k(c,folder(pid)))
    # a ring of raised ground about the anchorage: 0.35 of the way out, all round
    class Ring(TA._Raised):
        def _by_here(self,q):
            r=A.bearing_and_distance(x,q)[1]; R=A.bearing_and_distance(x,y)[1]
            return self._by if 0.55*R<=r<=0.55*R+150 else 0.0
    if x!=y: show("  ringed by 40 m",k(Ring(c,(0,0,0,0),40.0),folder(pid)))
    if m!=x:
        class R2(TA._Raised):
            def _by_here(self,q): r=A.bearing_and_distance(m,q)[1]; return self._by if 120<=r<=200 else 0.0
        show("  mooring ringed",k(R2(c,(0,0,0,0),40.0),folder(pid)))
# a listed port made far worse
p=load_port(A.PORTS_DIR/"alfaques.yaml",c); x=p.anchorage.position; y=p.outer_road.position; R=A.bearing_and_distance(x,y)[1]
class Ring3(TA._Raised):
    def _by_here(self,q): r=A.bearing_and_distance(x,q)[1]; return self._by if .5*R<=r<=.5*R+200 else 0.0
show("Alfaques walled by 30 m:",k(Ring3(c,(0,0,0,0),30.0),folder("alfaques")))
