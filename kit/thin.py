import sys, math, json, os; sys.path[:0]=["/home/user/FreeSail/tools","/home/user/FreeSail"]; os.chdir("/home/user/FreeSail")
import numpy as np, yaml, build_heights as bh
D="/scratch/p147/"
exec(open(D+"trims.py").read().split("P={}")[0].split("import numpy as np, yaml, glob")[1].replace("from scipy import ndimage",""))
feats=[f for f in yaml.safe_load(open("data/charts/features/channel-west.yaml"))["features"] if f.get("lat_deg") is not None]
out=[]
for hid in ("falmouth-helford","plymouth-cawsand","scilly","brest-iroise","roscoff"):
    d=np.load(D+f"lab-{hid}.npz"); lab=d["lab"]; CL=d["CL"]/3600; CO=d["CO"]/3600; h=np.nan_to_num(d["ground"]-d["top"],nan=-50)
    # work only on a box about the bodies, to bound the filter's time
    ii,jj=np.where(lab>0); S=(slice(max(ii.min()-8,0),ii.max()+9),slice(max(jj.min()-8,0),jj.max()+9))
    lab,CL,CO,h=lab[S],CL[S],CO[S],h[S]
    disk=bh._disk(90, math.cos(math.radians(CL.mean())))
    op=bh._filter(bh._filter(h,disk,np.min),disk,np.max)
    thin=(lab>0)&(h>=5)&~(op>=5)
    tl,n=ndimage.label(thin)
    for k in range(1,n+1):
        m=tl==k; s=int(m.sum())
        if s<15: continue
        la,lo=CL[m],CO[m]; cla,clo=float(la.mean()),float(lo.mean())
        ext_m=math.hypot((la.max()-la.min())*111195,(lo.max()-lo.min())*111195*math.cos(math.radians(cla)))
        near=min(feats,key=lambda f:(f["lat_deg"]-cla)**2+((f["lon_deg"]-clo)*math.cos(math.radians(cla)))**2)
        dn=math.hypot((near["lat_deg"]-cla)*111195,(near["lon_deg"]-clo)*111195*math.cos(math.radians(cla)))
        out.append(dict(patch=hid,cells=s,lat=round(cla,5),lon=round(clo,5),extent_m=round(ext_m),max_over_tide=round(float(h[m].max()),1),body=int(np.bincount(lab[m]).argmax()),near=near["id"],near_m=round(dn)))
    print(hid,"done",flush=True)
out.sort(key=lambda r:-r["cells"])
json.dump(out,open(D+"thin.json","w"),indent=1)
print("total thin cells in components>=15:",sum(r["cells"] for r in out))
for r in out[:15]: print(r)
