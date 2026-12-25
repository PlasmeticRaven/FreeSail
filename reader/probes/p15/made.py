from far import *
for d in (4500,7000,9000):
    w=world(pos=(37.0,-0.5)); put(w,"brig-sloop","france",at(w,130,d),"patrolling off Cartagena within 5 miles",name="Fly"); put(w,"frigate","france",at(w,132,d+300),"patrolling off Cartagena within 5 miles",name="Bee"); w.run(120)
    its=(w.readings["strangers"] or {}).get("items",[]); print(d,[(i["made_out"],str(i.get("text") or i.get("words") or {k:i[k] for k in i if k in("name","kind","rig")})[:170]) for i in its])
    m=ask(w,"0",deck=True); s=m[1]["snapshot"]["ships"]; b=math.degrees(math.atan2(s[0]["at"][1],s[0]["at"][0])); pic,req=ask(w,"%.2f"%((b+.7)%360),deck=True,glass="high"); g=draw(req); save(g,"made_%d"%d)
