import os,sys,math,random; S='SCRATCH'; os.chdir(S+'/p1'); sys.path.insert(0,os.getcwd())
from freesail.orders import navigation as N
R=random.Random(1); c={}; bad=0
for i in range(400000):
    a=[R.uniform(0,2*math.pi) for _ in range(4)]; a[3]=a[2]+R.uniform(-.6,.6)
    if i%5==0: a[1]=a[2]
    o=N._crosses(*a); c[o]=c.get(o,0)+1
    for sq in(True,False): bad+=bool(o=="eye" or (o and sq))!=(o=="eye" or (o=="wake" and sq))
print(c,'differ',bad)
