import json,sys
def d(a,b,p=''):
    if type(a)!=type(b): print(p,str(a)[:80],str(b)[:80]); return
    if isinstance(a,dict):
        for k in sorted(set(a)|set(b)):
            if k not in a or k not in b: print(p,k,'only one')
            else: d(a[k],b[k],p+'/'+k)
    elif isinstance(a,list):
        if len(a)!=len(b): print(p,'len',len(a),len(b)); return
        for i,(x,y) in enumerate(zip(a,b)): d(x,y,p+f'/{i}')
    elif a!=b: print(p,str(a)[:80],'|',str(b)[:80])
for g in sys.argv[1:]:
    print('==',g); d(json.load(open(g+'.v0.json')),json.load(open(g+'.r1.json')))
