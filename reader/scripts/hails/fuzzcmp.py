import json,os,collections
S=os.environ['S']; L=lambda n:json.load(open(f'{S}/hl/fuzz.{n}.json')); m,s,o=L('mend'),L('stage'),L('old')
src=open(f'{S}/hl/fuzz.py').read(); extra=eval(src[src.index('extra=')+6:src.index(".split('|')",src.index('extra='))])
extra=extra.split('|')
print('taken',{n:sum(v[0] is not None for v in d.values()) for n,d in(('mend',m),('stage',s),('old',o))})
gram=[u for u in m if u not in extra and m[u][0]]
hl=[u for u in gram if m[u][0]!='a sail within hail']
print('grammar sayings taken for a hail/hailed/answered:',len(hl)); print('  ',hl)
print('taken for a sail within hail',len(gram)-len(hl)); w=[u for u in gram if m[u][0]=='a sail within hail']; print('  ',w[:400:7])
print('director differs:',[(u,m[u]) for u in m if m[u][0] and m[u][1] not in(m[u][0],'a hail')][:10])
print('--- plain sayings, refused by the mend'); print('  taken by old:',[u for u in extra if m[u][0] is None and o[u][0]]); print('  refused by old too:',[u for u in extra if m[u][0] is None and not o[u][0]])
print('  taken by stage and refused by mend:',[u for u in extra if m[u][0] is None and s[u][0]])
print('--- plain sayings, taken as'); d=collections.defaultdict(list); [d[m[u][0]].append(u) for u in extra if m[u][0]]; [print('  ',k,v) for k,v in d.items()]
