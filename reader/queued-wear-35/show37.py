import json,sys,glob
from look37 import judge
for f in sorted(glob.glob(f'out37/{sys.argv[1]}-*-{sys.argv[2] if len(sys.argv)>2 else 7}.json')):
    for o in json.load(open(f)):
        j=judge(o)
        if j not in('ok','skip'):
            print('##',f[6:-5],j,{k:o.get(k) for k in('g','scene','gap','seq','end','mode','target','head','pending','u','tack')})
            for x in o.get('said',[]): print('     ',x[0],'|',x[2][:150])
            for x in o.get('log',[])[-9:]: print('         ',x[0],x[1],x[2][:150])
