import json,glob,os
S='/scratch/'; n=same=0
for f in sorted(glob.glob(S+'d6_prz/*.json')):
    g=f.replace('d6_prz','d6_trunk')
    if not os.path.exists(g): continue
    n+=1; a,b=json.load(open(g)),json.load(open(f)); same+=a==b
    if a!=b:
        x,y=a[-1],b[-1]; print(os.path.basename(f),'player log same',x[1]==y[1],'places same',all(p[3]==q[3] for p,q in zip(a,b)),[(p[0],p[2],q[2]) for p,q in zip(x[4],y[4]) if p!=q])
print(n,'both measured',same,'the same whole')
