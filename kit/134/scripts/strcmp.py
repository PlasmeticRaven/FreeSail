import json
S='/scratch/'
L=lambda f:{(x['spot'],x.get('how'),x.get('kn')):x for x in map(json.loads,open(S+f))}
a,b=L('so_streams.jsonl'),L('so_streams_v9.jsonl'); n=0
for k in b:
    if json.dumps(a[k])==json.dumps(b[k]): n+=1
    else: print(k,[(q,a[k].get(q),b[k].get(q)) for q in b[k] if a[k].get(q)!=b[k].get(q)][:3])
print(len(b),'of',len(a),'runs;',n,'the same whole')
