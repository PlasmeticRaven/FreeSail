from meas import *
names=sys.argv[2:]; ims=[]
for n in names:
    try: w=world(ship=n,pos=(37.0,-0.5),wind_speed_kn=16.,wind_from_deg=20.)
    except Exception as e: print(n,repr(e)[:150]); continue
    for o in ("set the topsails","set the courses","set the main sail","set the foresail","set the lug sails","set the lateen"): w.submit(o)
    w.run(300); row=[]
    for face in ("0","90","180"):
        m=ask(w,face,deck=True)
        if isinstance(m,str): print(n,m); break
        if face=="0": st=stand(m[1]["ship"]); g_=m[1]["ship"]; print(n,"eye",[round(x,2) for x in st["at"]],"half %.2f"%st["half"],"wl %.1f"%g_["hull"]["length_waterline_m"],"heel %.1f"%math.degrees(m[1]["snapshot"]["ship"]["heel"]),"masts",[round(s["x_m"],1) for s in g_["spars"] if s["class"]=="mast"],flush=True)
        g=draw(m[1]); row.append(Image.fromarray(g["img"].astype("uint8")).resize((427,240)))
    if row: ims.append(row)
im=Image.new("RGB",(1281,240*len(ims)))
for i,r in enumerate(ims):
    for j,x in enumerate(r): im.paste(x,(j*427,i*240))
im.save("/tmp/probes/p15/%s.png"%sys.argv[1])
