import re,sys
T={}
def g(f,pat,b=300,a=700,n=3):
    t=T.setdefault(f,re.sub(r'\s+',' ',re.sub(r'[-­]\s*\n\s*','',open('docs/references/pilots/'+f,encoding='utf-8',errors='replace').read())))
    ms=list(re.finditer(pat,t,re.I)); print(f'\n##### {f[:14]} ~ {pat} : {len(ms)}'); last=-9999
    k=0
    for m in ms:
        if m.start()<last+a: continue
        last=m.start(); print('>>',t[max(0,m.start()-b):m.start()+a]); k+=1
        if k>=n: break
sm='smyth-1824-memoir-sicily-ocr.txt';to='tofino-1787-derrotero-costas-espana-mediterraneo-ocr.txt';p6='purdy-1826-new-sailing-directions-mediterranean-ocr.txt'
g(sm,'scarcely room to moor|five and a half fathoms|low rocky point',700,900)
g(sm,'sixteen or seventeen|Canneto',500,900,2)
g(sm,'stiff mud',400,600,2)
g(to,'Obispo',500,600,3)
g(to,'Arrabal, que|del Arrabal|Trinidad',500,700,4)
g(to,'Mora[bv]|Bug[ií]a',200,800,4)
g('lamberti-1844-portolano-del-mare-mediterraneo-ocr.txt','Marsa ?s[ci]|Scirocco \(',200,700,3)
g(p6,'Marsa Sc|Marsa S[ci]',200,900,2)
g(p6,'marble pillar',700,1300,1)
g(p6,'Scilla|Scylla',200,500,4)
g('smyth-1854-the-mediterranean-ocr.txt','Scylla|Scilla,',200,400,6)
