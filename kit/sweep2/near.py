import sys; X=sys.argv[1:]; sys.argv=["x"]; exec(open("/tmp/claude-0/s/090418368502/scratchpad/p147/f352/berth.py").read().split("if __name__")[0])
from freesail.world.ports import load_port,port_files
for k in X:
    m=load_port(port_files()[k],c).anchorage; print("==",k,m.feature_id,round(c.depth_at(m.position)/FM,1),"fm; shore",round((c.coast_distance(m.position) or (9e9,))[0]))
    print("   "+"; ".join(f"{f.id}({f.kind[:4]}) {d:.0f} {P(b)}" for d,b,f in about(m.position,6500,None,16) if f.id!=m.feature_id))
