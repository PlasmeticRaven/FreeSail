S='SCRATCH'; v=S+'/v311/bin/python'; O=S+'/out22'
L=[l.split() for l in open(S+'/kit22/s3/cap-runs.txt') if l.startswith('in ')]
R={k:[l for l in L if l[1]==k] for k in {l[1] for l in L}}
def twelve(k):
    W=sorted({l[4] for l in R[k]}); at=R[k][0][7]; d=R[k][0][2]
    return [['in',k,d,s,w,h,'14',at] for w in W for s,h in(('topsail-schooner','10'),('seventy-four','10'),('merchant-brig','16'),('frigate-36','16'))]
def job(t,r): n=f"cap-{t}-{r[1]}-{r[3]}-{r[4]}-{r[5]}"; return f"cd {S}/{t}; timeout 1200 {v} {S}/kit22/s3/cap.py {' '.join(r)} > {O}/{n}.txt 2>&1"
q=[]
for k,new in(('morlaix','p22'),('la-rochelle','p22'),('leghorn','p22'),('horta','w22'),('la-goletta','w22')):
    for r in R[k]+twelve(k): q+=[job('b22',r),job(new,r)]
for k in('st-pauls-bay','tabarka','carloforte','girgenti'):
    for r in twelve(k): q+=[job('b22',r),job('w22',r)]
P='san-sebastian-de-la-gomera collo le-havre porto-farina alderney ivica maddalena st-pauls-bay tabarka bizerta dunkirk la-goletta naples reggio st-peter-port almeria tarifa trapani gaeta angra girgenti licata san-fiorenzo horta le-palais lagos carloforte tangier'.split(); assert len(P)==28
g=[f"cd {S}/{t}; timeout 1500 {v} {S}/let22.py {O}/let-{t}-{k}.txt {k} > {O}/let-{t}-{k}.err 2>&1" for k in P for t in('b22','w22')]
open(S+'/l26','w').write('\n'.join(q+g)+'\n'); print(len(q),len(g))
