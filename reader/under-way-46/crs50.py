import subprocess,concurrent.futures as C
S='SCRATCH'
J=[(t,*a) for a in (('falmouth','frigate-36','12','9','270','get under way and steer S by E'),('ceuta','brig','12','9','45','get under way and steer NNW'),('ceuta','brig','12','9','45','get under way and steer E by S'),('dover','brig','12','9','135','get under way and steer SSW'),('dover','brig','12','9','135','get under way and steer ENE'),('lisbon','seventy-four','12','9','270','get under way and steer SSW'),('lisbon','seventy-four','12','9','225','get under way and steer WNW'),('falmouth','frigate-36','12','9','135','get under way and steer SSW'),('falmouth','seventy-four','12','9','135','get under way and steer SSW'),('falmouth','frigate-36','12','9','270','get under way on the larboard tack'),('ceuta','brig','12','9','45','get under way on the larboard tack')) for t in('b0','b1')]
def f(j):
    r=subprocess.run([S+'/v311b/bin/python',S+'/one44.py',*j,'captain','-q'],capture_output=True,text=True).stdout.splitlines(); g=[x for x in r if 'ship.aground' in x]; a=[x for x in r if 'aweigh' in x]
    return (r[-1] if r else str(j))+' | '+' '.join(x[:70] for x in g)+' | '+' '.join(x[:210] for x in r if 'lies to the tide' in x or 'by the chart' in x or 'ship.under_way' in x)
with C.ThreadPoolExecutor(2) as P:
    for x in P.map(f,J): print(x,flush=True)
