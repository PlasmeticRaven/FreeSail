"""The day's runs set side by side: python3 daycure.py A B (folders under day/: g5, t5, w1 by prefix)"""
import json,glob,os,sys
S='/scratch/day/'; A,B=sys.argv[1:3]; n=0
for f in sorted(glob.glob(S+B+'_*.json')):
    g=f.replace(S+B+'_',S+A+'_')
    if not os.path.exists(g): continue
    n+=1; a,b=json.load(open(g)),json.load(open(f)); k=os.path.basename(f)[len(B)+1:-5]
    first=next((x[0]//3600 for x,y in zip(a['places'],b['places']) if x!=y),None)
    log=next((x[0]//3600 for x,y in zip(a['places'],b['places']) if x[1]!=y[1]),None)
    ag=lambda r:{s:(v['h']) for s,v in r['aground'].items()}
    print(k,'| first differs at hour',first,'player log at',log,'|',A,ag(a),'|',B,ag(b),'| woken again',A,[x for x in a.get('wakes',[])],B,[x for x in b.get('wakes',[])],'| empty at sleep',[x for x in b.get('sleeps',[]) if x[2]==0])
print(n)
