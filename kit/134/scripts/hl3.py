# the code's own search beside the old twin, over the same lines as hl2
import sys, json
from multiprocessing import Pool
sys.path.insert(0,"/scratch")
import hl; from hl import *
def chk(r):
    w=hl.W["w"]; pl=C.Planner(w); s,e=Position(*r[0]),Position(*r[1])
    n=pl._round_headland(s,e); return r, [m[0] for m in n], crosses(w,s,n,e)
if __name__=="__main__":
    for reg in sys.argv[1:]:
        rows=json.load(open(f"/scratch/mend_{reg}.json"))
        with Pool(4,initializer=init,initargs=(reg,)) as p: R=p.map(chk,rows,chunksize=20)
        cyc=[(r,n,x) for r,n,x in R if r[3]]; oth=[(r,n,x) for r,n,x in R if not r[3]]
        print("==",reg,"blocked",len(R),"| not cycling:",len(oth),"changed",sum(r[6]!=n for r,n,x in oth),"| cycling",len(cyc),"were off the land",sum(not r[4] for r,_,_ in cyc),"now off the land",sum(not x for _,_,x in cyc),"worse",sum((not r[4]) and bool(x) for r,_,x in cyc))
        for r,n,x in cyc: print("  ",r[0],r[1],r[6][:3],"was","crossing" if r[4] else "off the land","->",n,x or "off the land")
