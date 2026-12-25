from s35 import *
course=float(sys.argv[1]) or None; wd=float(sys.argv[2]); near=None if sys.argv[3]=="-" else float(sys.argv[3]); mark=sys.argv[4]=="1"
w,tr,end=sailing_out("falmouth",wd,near,"bound for Brest",course=course,mark=mark)
if len(sys.argv)>5:
    R=w.chart.find_feature("the Black Rock").position; a,b=map(int,sys.argv[5].split("-")); M=C._mark(w,CH)[1]
    for t,p,li,ac,st,so in tr[::6]:
        if a<=t<=b: br,d=bearing_and_distance(p,R); print("   ",t,f"{p.lat_deg:.4f} {p.lon_deg:.4f}","rock",round(br),f"{d/1852:.2f}","mark",f"{nm(p,M):.2f}","account off",f"{nm(p,ac):.2f}","leg",li,st,"STANDS ON" if so else "")
    for e in w.log:
        if a<=e.tick<=b and not e.kind.startswith(("evolution.step","crew","sail.tr","yard","lookout.gl")): print("   ",e.tick,e.kind,e.text[:190])
