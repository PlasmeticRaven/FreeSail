import sys,numpy as np
B="/scratch/p147/2bii/"; src=open(B+"works.py").read(); exec(src[src.index("def comps"):src.index("for hid in")])
import json; HAT=json.load(open(B+"hat.json"))
for hid in ("falmouth-helford","plymouth-cawsand","brest-iroise","roscoff","scilly"):
    row=[]
    for tag in ("b2i","s4","b6"):
        a=np.load(f"{B}{tag}/{hid}.npz"); el,h,hi=a["el"],a["h"],HAT[hid][0]+.2; wet=np.nan_to_num(h,nan=9)<-0.3; l=comps(wet); big=np.bincount(l[l>=0]); sea=wet&(big[np.maximum(l,0)]>400)
        fl=sea&(el>hi); dr=sea&(el>=0)&(el<=hi); gr=(np.nan_to_num(h,nan=-9)>0)&(el<0); row.append((int(fl.sum()),int(dr.sum()),int(gr.sum())))
        if tag=="b2i": water0=el<0
        if tag=="b6": nw=int((fl&water0).sum())
    print(f"{hid:18s} real water standing as land over the tide: 2b-i {row[0][0]:6d} step 4 {row[1][0]:6d} with the ways {row[2][0]:6d} (of them water in 2b-i {nw}); drying {row[0][1]} {row[1][1]} {row[2][1]}; ground of the model still water {row[0][2]} {row[1][2]} {row[2][2]}")
