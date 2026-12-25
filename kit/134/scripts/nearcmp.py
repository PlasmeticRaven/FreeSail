import json
S='/scratch/'
L=lambda f:{(x['reg'],x['port'],x['how'],x['kn']):x for x in map(json.loads,open(S+f))}
a,b=L('near_new.jsonl'),L('near_new_v9.jsonl'); n=0
for k in b:
    d=[(q,a[k].get(q),b[k].get(q)) for q in ('least','shoal','aground','found','end','t_end') if a[k].get(q)!=b[k].get(q)]
    if d or a[k]!=b[k]: print(k,d or 'other fields')
    else: n+=1
print(len(b),'runs',n,'the same whole')
