# eighteen more at the seven roads (out22/more-*), old and new
import glob,re,collections,os
T=collections.defaultdict(dict)
for f in glob.glob('out22/more-*.txt'):
    t,r=os.path.basename(f)[5:-4].split('-',1); m=re.match(r'(.*)-(merchant-brig|frigate-36|topsail-schooner)-(\d+)-(\d+)$',r)
    L=[l for l in open(f) if l.startswith('## ')]; T[m[1]].setdefault((m[2],m[3],m[4]),{})[t]=L[-1] if L else 'NONE'
for k,D in sorted(T.items()):
    g=lambda t:sum('AGROUND' in d[t] for d in D.values()); h=lambda t:sum('at anchor in' in d[t] for d in D.values()); q=lambda t:sum('at anchor' in d[t] for d in D.values())
    print(k,len(D),'ashore',g('b22'),'->',g('w22'),'| in port',h('b22'),'->',h('w22'),'| any anchor',q('b22'),'->',q('w22'),[a for a in D if 'NONE' in D[a].values()])
    for a,d in sorted(D.items()):
        if ('AGROUND' in d['b22'])!=('AGROUND' in d['w22']): print('   ','lost by new ' if 'AGROUND' in d['w22'] else 'saved by new',a,'|',[d[t].split('|')[1]+d[t].split('|')[3] for t in d])
