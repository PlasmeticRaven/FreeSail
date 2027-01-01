import json,os; S=os.environ['S']; o,n=(json.load(open(f'{S}/sw/{t}.json')) for t in('se','ss'))
short=lambda f,w: f is not None and f-w>max(1,f/4)
print('ports',len(n),'with a figure',sum(1 for v in n.values() if v['fig'] is not None),'before',sum(1 for v in o.values() if v['fig'] is not None))
print('short before',len([k for k,v in o.items() if short(v['fig'],v['water'])]),'now',len([k for k,v in n.items() if short(v['fig'],v['water'])]))
m=[k for k in n if n[k]['at']!=o[k]['at']]; print('moved',len(m))
for k in m:
    a=short(n[k]['fig'],o[k]['water']); b=short(o[k]['fig'],o[k]['water'])
    print(f"{k:28} fig {o[k]['fig']}->{n[k]['fig']} water {o[k]['water']:.1f}->{n[k]['water']:.1f} now short {short(n[k]['fig'],n[k]['water'])} | mark alone back: caught {a} | block back: caught {b}")
print('figure changed, not moved',[k for k in n if k not in m and n[k]['fig']!=o[k]['fig']]); print('spots moved',[(k,s) for k in n for s in n[k]['spots'] if n[k]['spots'][s]!=o[k]['spots'].get(s)])
