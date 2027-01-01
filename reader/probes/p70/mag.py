import sys; A=sys.argv[:]; sys.argv=[A[0],"read0","x"]; exec(open(A[0].replace("mag.py","rise.py")).read().split("if sys.argv[1]==\"read\"")[0].replace('if sys.argv[1]=="write"','if False').replace("else: old","if False: old"))
def nums(x):
    if isinstance(x,(int,float)) and not isinstance(x,bool): return [x]
    if isinstance(x,dict): return [v for k in sorted(x) for v in nums(x[k])]
    if isinstance(x,list): return [v for y in x for v in nums(y)]
    return []
old=json.loads(open(A[1]).read()); new=json.loads(json.dumps(out)); at=[];z=[];shape=0
for k in new:
    for a,b in zip(old[k],new[k]):
        at.append(max(abs(a[0][0]-b[0][0]),abs(a[0][1]-b[0][1]))); p,q=nums(a[2]),nums(b[2])
        if len(p)!=len(q): shape+=1; continue
        z.append(max([abs(x-y) for x,y in zip(p,q)] or [0]))
print("marks",len(at),"place most",max(at),"solids' numbers most",round(max(z),1),"over a metre",sum(v>1 for v in z),"other shape",shape)
