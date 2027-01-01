# ruff: noqa
"""The player's frigate: the pilot taken at his hail and given the conn; and her own courses to the outer road, the new mark and Carrick Road; and whether the mark is anywhere on the player's chart."""
import sys; sys.argv=["x"]; exec(open(sys.path[0]+"/sail.py").read().split('if __name__')[0])
import re
def hail(wind):
    w=world_at({"lat_deg":50.05,"lon_deg":-5.03},ship=FRIGATE,heading=0.0,speed=4.0,wind=WINDS[wind],nation="britain",start=datetime(1805,6,12,9,0)); w.submit("set plain sail"); st={}
    for k in range(6*180):
        w.run(20)
        if "h" not in st and events(w,"port.pilot_hail"): st["h"]=k//3; w.submit("take the pilot")
        if "a" not in st and events(w,"port.pilot_aboard"): st["a"]=k//3; st["conn"]=w.submit("let the pilot take her in").text
        if "b" not in st and events(w,"port.pilot_berth"): st["b"]=k//3; w.submit("come to an anchor")
        if events(w,"ship.aground"): st["AGROUND"]=events(w,"ship.aground")[0].text[:150]; break
        if "b" in st and events(w,"ship.brought_up"): break
    o=w.ports.ports["falmouth"]; print("  hail",wind,{k:v for k,v in st.items()},"| Carrick Road off",round(nm(w.position,o.anchorage.position),2),"anchored",w.at_anchor)
    for e in w.log:
        if e.kind=="order.accepted" and "; steer " in e.text and " for " in e.text and wind=="SW": print("      ",e.text[:150])
    for e in list(w.log)[-400:]:
        if wind=="E" and ("pilot" in e.kind): print("      ",e.kind,e.text[:170])
def own(wind,marks):
    w=world_at({"lat_deg":50.10,"lon_deg":-5.015},ship=FRIGATE,heading=0.0,speed=4.0,wind=WINDS[wind],nation="britain",start=datetime(1805,6,12,9,0)); w.submit("set plain sail"); said=[]; near=9; R=w.chart.feature("black-rock-falmouth").position
    for m in marks:
        e=w.submit(f"shape a course for {m}"); said.append(e.text[:230]); M=w.ports.ports["falmouth"]
        to={"Falmouth outer road":M.outer_road.position,"Carrick Road":M.anchorage.position}.get(m) or type(M.anchorage.position)(50+8.54/60,-(5+1.5/60)); best=99
        for _ in range(180):
            w.run(20); d=nm(w.position,to); near=min(near,nm(w.position,R)*1.852)
            if events(w,"ship.aground") or d<0.12 or d>best+0.15: break
            best=min(best,d)
        if events(w,"ship.aground"): break
    print("  own",wind,marks,"| ended",round(d,2),"nm off the last mark, nearest the rock",round(near,2),"km | aground:",[e.text[:110] for e in events(w,"ship.aground")]); [print("      ",x) for x in said]
for x in ("SW","S","W","E"): hail(x)
for m in (["Falmouth outer road","Carrick Road"],["Falmouth outer road","50 08.54 N 5 01.50 W","Carrick Road"]): own("SW",m)
from freesail.api import queries
w=world_at({"lat_deg":50.10,"lon_deg":-5.015},nation="britain"); import pkgutil,freesail.api as A
for name in ("the chart","the pilotage of Falmouth","the sailing directions for Falmouth","the port of Falmouth","ask the pilot for the way in"): print("  asked",name,"->",w.submit(name).text[:260])
