import json,glob,os,sys
S='/scratch/'; A,B=sys.argv[1:3]; n=same=0
for f in sorted(glob.glob(S+B+'/*.json')):
    g=f.replace(B,A)
    if not os.path.exists(g): print('no',os.path.basename(f)); continue
    n+=1; a,b=json.load(open(g)),json.load(open(f)); same+=a==b
    if a!=b:
        x,y=a[-1],b[-1]; print(os.path.basename(f),'log',x[1]==y[1],'places',all(p[3]==q[3] for p,q in zip(a,b)),[(p[0],p[2],q[2]) for p,q in zip(x[4],y[4]) if p!=q][:8])
print(A,B,n,'both',same,'the same whole')
