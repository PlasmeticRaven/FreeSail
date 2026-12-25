import json,sys,collections
def w(a,b,p=''):
    if type(a)!=type(b): yield p,a,b
    elif isinstance(a,dict):
        for k in sorted(set(a)|set(b)): yield from w(a.get(k),b.get(k),p+'.'+str(k))
    elif isinstance(a,list):
        if len(a)!=len(b): yield p+'#len',len(a),len(b)
        for i,(x,y) in enumerate(zip(a,b)): yield from w(x,y,p+f'[{i}]' if p else '')
    elif a!=b: yield p,a,b
A,B=[json.load(open(x)) for x in sys.argv[1:3]]
c=collections.Counter(); ex={}
for p,a,b in w(A,B): c[p]+=1; ex.setdefault(p,(a,b))
print(sys.argv[1],len(A),len(B)); 
for p,n in c.most_common(12): print('  ',n,p,str(ex[p])[:260])
