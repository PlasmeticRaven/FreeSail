# by the geometry alone: from the outer road, how many channel marks lie to landward (nearer the berth than she is, or astern of her way to the last)?
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from lay import *
for k in sys.argv[1:]:
    p=load_port(port_files()[k],c); p.track_notes={'to_sea':{'reached_nm':0.2}}; L=pl._port_track(p,'to_sea'); r=p.outer_road.position; sea=L[-1].position
    ch=[l for l in L if l.kind=='channel']; back=[l for l in ch if ang(BD(r,l.position)[0],BD(r,sea)[0])>90 and BD(r,l.position)[1]>0.2*1852]
    print(k,'channel marks',len(ch),'| of them astern of a ship in the outer road',len(back),'| the road is',round(BD(p.anchorage.position,r)[1]/1852,2),'nm from the berth','| a ship between two marks has one astern:',len(ch)>=2)
