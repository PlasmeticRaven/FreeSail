import sys,collections
S='OUT/'
R=collections.defaultdict(dict)
for l in open(S+'all.txt'):
    a=[x.strip() for x in l.split(' | ')]
    if len(a)<8: continue
    R[a[0]][a[1]]=dict(over=int(a[2]),least=float(a[4]),low=float(a[5]),dry=a[6],dang=eval(a[7]))
print(len(R),'ports')
B={'alfaques':.5,'arrecife':.5,'bougie':.5,'brest':.5,'cabras':.5,'paimboeuf':.5,'port-mahon':.5,'rochefort':.5,'san-sebastian-de-la-gomera':.5,'trapani':.5,'las-palmas':.4,'st-marys':.4,'oporto':.3,'st-peter-port':.3,'lisbon':.2,'mgarr':.15,'civita-vecchia':.1,'santander':.1,'dartmouth':.05,'ferrol':.05,'palma':.05,'poole':.05}
F=['0.5','0.4','0.3','0.2','0.15','0.1','0.05']
print('port | builder | dry-land-free largest | above the datum largest | 3.4 m + 0.5 at the lowest tide largest | no danger within its reach | both | (least at the builder\'s figure, dangers)')
for k in sorted(B):
    m=[x for x in R if x==k] or [x for x in R if k[:8] in x]
    if not m: print(k,'NOT FOUND'); continue
    r=R[m[0]]
    g=lambda t: next((f for f in F if t(r[f])),'none')
    b=r.get(str(B[k]))
    print(m[0],B[k],g(lambda v:v['dry']=='None'),g(lambda v:v['least']>=0),g(lambda v:v['low']>=3.9),g(lambda v:not v['dang']),g(lambda v:v['low']>=3.9 and not v['dang']),(b['least'],b['low'],b['dang']),'dangers by figure',[len(r[f]['dang']) for f in F],sep=' | ')
print('today dry:',sorted(k for k,r in R.items() if r['today']['dry']!='None'))
print('today under the datum:',sorted(k for k,r in R.items() if r['today']['least']<0))
print('over at start today',sum(1 for r in R.values() if r['today']['over']),sorted(k for k,r in R.items() if r['today']['over']))
