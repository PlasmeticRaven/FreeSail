# the ways out (or in) of the ports, laid as a captain sails them: from the berth, turning when a mark is reached at the figure or is abeam
# lay.py out|in PORT|all [FIGURES]     reads and prints only; run from the root of the tree
import sys,os,math; sys.path.insert(0,os.getcwd())
from types import SimpleNamespace as N
from freesail import units
from freesail.world import captains as C, regimes as R
from freesail.world.chart import load_chart; from freesail.world.ports import load_port,port_files
from freesail.world.tide import load_tide; from freesail.world.geo import bearing_and_distance as BD,destination as D
NM=1852.0; c=load_chart('atlantic-east'); tide=load_tide(); w=N(chart=c); w.dealings=N(ports={})
class Pl(C.Planner):
    def __init__(s,w): s.world=w
pl=Pl(w)
def ang(a,b): return abs((a-b+180)%360-180)
def lay(port,which,fig,start=None,step=15.0):
    port.track_notes={which:{'reached_nm':fig}} if fig else {}
    legs=pl._port_track(port,which); a=port.anchorage.position if which=='to_sea' else port.outer_road.position
    if which=='in' and (not legs or legs[-1].kind!='anchorage'): legs.append(C.Leg(port.anchorage.name,port.anchorage.position,'anchorage',0.5,port=port.id))
    at=start or a; plan_from=at; i=0; path=[at]; skipped=[]; course=None; standing=False; guard=0
    def reached(i,at):
        L=legs[i]; b,d=BD(at,L.position)
        if d<=L.reached_nm*NM: return True
        if L.kind=='channel' or (L.kind in('to','out') and i>0 and L.reached_nm<=1.0):
            s=legs[i-1].position if i else plan_from
            return ang(b,BD(s,L.position)[0])>90 and d<=2*NM
        return False
    turns=[]
    while i<len(legs) and guard<9000:
        L=legs[i]; guard+=1
        if reached(i,at):
            if len(path)==1: skipped.append(L.words)
            i+=1; turns.append((L.words,round(BD(at,L.position)[1])))
            if i<len(legs) and L.kind=='channel' and legs[i].kind=='out' and c.line_passes(at,legs[i].position,units.CABLE) and course is not None: standing=True; continue
            standing=False; course=None; continue
        if standing and not c.line_passes(at,L.position,units.CABLE): standing=False; course=None
        if course is None: course=BD(at,L.position)[0]
        if not standing and guard%10==0: course=BD(at,L.position)[0]
        at=D(at,course,step); path.append(at)
        if which=='in' and L.kind=='anchorage' and BD(at,L.position)[1]<=0.02*NM: break
        if len(path)*step>14*NM: break
    return legs,path,skipped,turns
def measure(port,path,skip=185.0,upto=None):
    lo,hi=R.tide_span(tide,port.anchorage.position); least=(99,None,0); dry=None; run=0; prev=path[0]; dn={}
    fs=[f for f in c.nearby(path[len(path)//2],14*NM,C_KINDS) if f.is_hazard]
    for q in path[::1]:
        run+=BD(prev,q)[1]; prev=q
        if run<skip: continue
        d=c.depth_at(q)
        if d is None: continue
        if d<least[0]: least=(d,q,run)
        if d< -hi and dry is None: dry=(q,run)
    for f in fs:
        m=min((BD(q,f.position)[1],k) for k,q in enumerate(path[::3])); ext=max(float(f.extent_m),units.CABLE)
        if m[0]<=ext+185: dn[f.id]=(round(m[0]),round(ext),m[0]<=ext,m[1]*3)
    return dict(least=round(least[0],1),at=least[1],run=round(least[2]),low_tide=round(least[0]+lo,1),dry=dry and round(dry[1]),dangers=dn,span=(round(lo,1),round(hi,1)))
from freesail.world import chart as CH
C_KINDS=CH._HAZARD_SEARCH_KINDS
if __name__=='__main__':
    which={'out':'to_sea','in':'in'}[sys.argv[1]]; figs=[None]+[float(x) for x in (sys.argv[3].split(',') if len(sys.argv)>3 else '0.5,0.4,0.3,0.2,0.15,0.1,0.05'.split(','))]
    pf=port_files(); ks=list(pf) if sys.argv[2]=='all' else sys.argv[2].split(',')
    for k in ks:
        p=load_port(pf[k],c)
        if not (p.tracks or {}).get(which): continue
        for f in figs:
            legs,path,sk,tu=lay(p,which,f); m=measure(p,path)
            if len(ks)<12: print(f"{k:14s} {f or 'today':>5} legs {[(L.kind[:3],round(L.reached_nm,2)) for L in legs]} over at start {len(sk)} | least {m['least']} m at {m['run']} m run (lowest tide {m['low_tide']}) | dry land {m['dry']} | dangers {m['dangers']} | turns {[t[1] for t in tu]}",flush=True)
            else: print(k,f or 'today',len(sk),'berth' if sk and legs[0].kind in('anchorage','channel','out') and BD(p.anchorage.position,legs[0].position)[1]<60 else '',m['least'],m['low_tide'],m['dry'],[i for i,v in m['dangers'].items() if v[2]],sep=' | ',flush=True)
