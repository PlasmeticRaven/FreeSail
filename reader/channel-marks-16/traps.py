# the field's traps, by the planner itself: what kind and what reach each mark gets
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from lay import *
def show(k,which,f=0.2,**t):
    p=load_port(port_files()[k],c)
    if t: p.tracks=p.tracks|t
    p.track_notes={which:{'reached_nm':f}}; L=pl._port_track(p,which); a=p.anchorage.position
    print(f'{k} {which} {f}:',[(l.kind,l.reached_nm,round(BD(a,l.position)[1])) for l in L])
for k in('orotava','santa-cruz-de-tenerife','cabras','las-palmas'): show(k,'to_sea')          # the road first (it is the berth)
for k in('st-helier','torbay','weymouth','trapani'): show(k,'to_sea')                          # the berth first, no outer road
for k in('civita-vecchia','maddalena','toulon'): show(k,'to_sea')                              # neither
for k in('favignana','portsmouth'): show(k,'to_sea')
n=[];seaward=[];berthfirst=[]
for k,f in port_files().items():
    p=load_port(f,c); t=p.tracks or {}
    if not t.get('to_sea'): continue
    p.track_notes={'to_sea':{'reached_nm':0.2}}; L=pl._port_track(p,'to_sea'); r=p.outer_road.position; a=p.anchorage.position
    far=[round(BD(a,l.position)[1]/1852,1) for l in L if l.kind=='channel' and BD(a,l.position)[1]>3*1852]
    if far: seaward.append((k,far))
    if L[0].kind=='channel' and BD(a,L[0].position)[1]<100: berthfirst.append(k)
print('marks more than 3 miles from the berth that a figure would hold her to:',seaward); print('the berth itself held to the figure:',berthfirst)
# marks nearer each other than twice the figure; marks near the land
for k in('dartmouth','oporto','port-mahon','st-peter-port','rochefort','poole','santander','palma','palermo','ferrol','lisbon'):
    p=load_port(port_files()[k],c)
    for wh in('to_sea','in'):
        m=[C._mark(w,str(x)) for x in p.tracks.get(wh,[])]; m=[x[1] for x in m if x]
        gaps=[round(BD(x,y)[1]/1852,2) for x,y in zip(m,m[1:])]
        land=[]
        for q in m:
            r=next((s for s in range(20,1000,20) if any((c.depth_at(D(q,b,s)) or 0)<1 for b in range(0,360,30))),999); land.append(round(r/1852,2))
        print(k,wh,'gaps (nm)',gaps,'nearest water under 1 m at the datum (nm)',land)
