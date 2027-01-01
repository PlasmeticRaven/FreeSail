import subprocess,itertools,concurrent.futures as C,sys
S='SCRATCH'
J=[(t,'dover','frigate-36','12',h,wd,o) for h in('8.5','9','9.5','10','15','21','21.5') for wd in('210','225','240') for o in('get under way','get under way and steer S') for t in("b0","b1")]
def f(j):
    r=subprocess.run([S+'/v311b/bin/python',S+'/one44.py',*j,'captain','-q'],capture_output=True,text=True).stdout.splitlines(); return r[-1]+' | '+' '.join(x for x in r if 'lies to the tide' in x)[:150] if r else str(j)
with C.ThreadPoolExecutor(2) as P:
    for x in P.map(f,J): print(x,flush=True)
