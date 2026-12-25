import sys,re
n=sys.argv[1]; F='data/charts/features/'
def sub(f,a,b): s=open(f).read(); assert s.count(a)>=1,(n,s.count(a)); open(f,'w').write(s.replace(a,b,1))
def rm(f,i,key):
    s=open(f).read(); j=s.index(f'- id: {i}\n'); k=s.index('- id:',j+5); e=re.sub(key[0],key[1],s[j:k],count=1); assert e!=s[j:k]; open(f,'w').write(s[:j]+e+s[k:])
P={'scilla-in-shoal':lambda:(rm(F+'sicily.yaml','scilla-anchorage',(r'38\.25474','38.25330')),[sub('data/ports/scilla.yaml','38.25474','38.25330') for _ in range(3)]),
'sentence-other-depth':lambda:rm(F+'sicily.yaml','milazzo-road',('says: \'The road of Milazzo, twenty-five','says: \'The road of Milazzo, twenty')),
'figure-raised':lambda:rm(F+'biscay-north.yaml','aix-road',('depth_fathoms: 5.3','depth_fathoms: 7')),
'ground-not-stated':lambda:rm(F+'portugal.yaml','belem-road',('bottom: .*','bottom: not stated')),
'ground-empty':lambda:rm(F+'portugal.yaml','belem-road',('bottom: .*','bottom: ""')),
'ground-none-in-other-words':lambda:rm(F+'portugal.yaml','belem-road',('bottom: .*','bottom: unknown')),
'fathoms-as-digits':lambda:rm(F+'sicily.yaml','milazzo-road',('says: \'The road of Milazzo, twenty-five fathoms','says: \'The road of Milazzo, 15 fathoms')),
'port-off-the-list':lambda:sub('tests/test_ports.py','    "collo": "the depth sweep",\n','')}
P[n]()
