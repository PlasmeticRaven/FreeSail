# which marks of the way out lie within two miles of the berth; how the 37 and the 41 may be reckoned
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from lay import *
A=[];Bq=[];X=[];rows=[]
for k,f in port_files().items():
    p=load_port(f,c)
    if not (p.tracks or {}).get('to_sea'): continue
    p.track_notes={}; L=pl._port_track(p,'to_sea'); a=p.anchorage.position; ds=[(l.kind,round(BD(a,l.position)[1]),l.reached_nm) for l in L]
    first=ds[0]; berth=first[1]<=60; i=0; pas=[]
    while i<len(ds) and ds[i][1]<=ds[i][2]*NM: pas.append(ds[i]); i+=1
    rows.append((k,berth,ds,pas))
over_not_berth=[r[0] for r in rows if any(x[1]>60 for x in r[3])]; first_berth=[r[0] for r in rows if r[1]]; passed_berth=[r[0] for r in rows if r[3] and all(x[1]<=60 for x in r[3])]
first2=[r[0] for r in rows if r[2][0][1]<=2*NM and r[2][0][0]!='out']; first2all=[r[0] for r in rows if r[2][0][1]<=2*NM]
import json
print('over, not the berth',len(over_not_berth),over_not_berth); print('first mark the berth (60 m)',len(first_berth),first_berth); print('either',len(set(over_not_berth)|set(first_berth)))
print('first mark within 2 nm, whatever kind',len(first2all)); print('first within 2 nm and not the outer road',len(first2),first2)
kinds=lambda r:r[2][0][0]
print('first within its own reach',sum(1 for r in rows if r[3])); print('first is anchorage kind',[r[0] for r in rows if kinds(r)=='anchorage'],'first is out kind',len([r for r in rows if kinds(r)=='out']))
B37='augusta bougie brest cabras civita-vecchia dartmouth havre lampedusa las-palmas lisbon maddalena marsa-scirocco messina morlaix oporto orotava palermo palma poole port-mahon porto-palo rochefort san-sebastian santa-cruz-de-tenerife santander st-malo st-marys st-peter-port syracuse toulon favignana portsmouth san-fiorenzo st-helier torbay trapani weymouth'.split()
E_=set(over_not_berth)|set(first_berth); mine=lambda n:[x for x in E_ if n in x or x in n]
print('his, not mine',[n for n in B37 if not mine(n)]); print('mine, not his',[x for x in E_ if not any(n in x or x in n for n in B37)])
for r in rows:
    if r[3] or r[2][0][1]<=2.05*NM: print('  ',r[0],r[2][:5],'passed at the start',len(r[3]))
