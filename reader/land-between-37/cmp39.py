import json,sys,difflib,collections
for d in sys.argv[1:]:
    a,b=(json.load(open(f'out39/{t}-{d}.json')) for t in('b0','b1'))
    print('####',d,a['digest'],b['digest'],len(a['log']),len(b['log']))
    c=collections.Counter((x[3],x[4]) for x in b['asked']); print('   theirs, mine:',dict(c)); 
    for x in b['asked']:
        if x[3]!=x[4]: print('     differ',x)
    by=collections.OrderedDict()
    for x in b['asked']:
        if x[3]!='whole': by.setdefault((x[1],x[2],x[3]),[]).append(x)
    for k,v in by.items(): print('   ',k,'minutes',len({x[0] for x in v}),'ticks',v[0][0],'to',v[-1][0],'miles',v[0][9],v[-1][9],'hides up to m',min(x[5] for x in v),max(x[5] for x in v),'her head',v[0][7],'by ground',v[0][10],v[-1][10])
    f=lambda x:[f"{e[0]} {e[1]} {e[2][:26]} | {e[3][:210]}" for e in x['log']]
    for l in difflib.unified_diff(f(a),f(b),lineterm='',n=0):
        if l[0] in '+-' and not l.startswith(('+++','---')): print('  ',l)
