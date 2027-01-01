import subprocess,concurrent.futures as C
S='SCRATCH'
J=[]
for wd,pt in ((0,'E'),(45,'SE by S'),(180,'NNE'),(270,'NNE')):
    for t,o in (('b0','get under way'),('b1','get under way'),('b1',f'get under way and steer {pt}')): J.append((t,'messina','frigate-36','12','9',str(wd),o))
for p,s,wd,pt in (('falmouth','frigate-36',45,'SSE'),('falmouth','frigate-36',270,'SSE'),('cadiz','frigate-36',315,'SE by S'),('port-mahon','brig',225,'SE'),('port-mahon','brig',315,'ESE')):
    for t,o in (('b0','get under way'),('b1',f'get under way and steer {pt}')): J.append((t,p,s,'12','9',str(wd),o))
def f(j):
    r=subprocess.run([S+'/v311b/bin/python',S+'/one44.py',*j,'captain','-q'],capture_output=True,text=True).stdout.splitlines()
    aw=[x for x in r if 'hoist away the jib' in x or 'Helm a-lee' in x]; g=[x for x in r if 'ship.aground' in x]
    return ' '.join(j)+' => '+(r[-1].split('END')[-1] if r else '?')+' | aweigh~ '+(aw[0].split()[0] if aw else '-')+' strikes '+(g[0][:150] if g else '-')+' | '+' ; '.join(x[:130] for x in r if 'paid off' in x or 'cast' in x or 'box' in x.lower())
with C.ThreadPoolExecutor(4) as P:
    for x in P.map(f,J): print(x,flush=True)
