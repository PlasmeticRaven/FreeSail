import concurrent.futures as cf,subprocess,os,glob,sys,json
S='SCRATCH'; N=sorted(os.path.basename(f)[:-5] for f in glob.glob(S+'/g1/data/scenarios/*.yaml'))
def one(j):
    t,n=j; o=f'{S}/out31/{t}-{n}.json'
    try: r=subprocess.run([f'{S}/v311b/bin/python',f'{S}/sweep32.py',n,'2',o],cwd=f'{S}/{t}',env={**os.environ,'PYTHONHASHSEED':'0'},capture_output=True,text=True,timeout=1500); return j,r.stderr[-400:]
    except subprocess.TimeoutExpired: return j,'TIME'
with cf.ThreadPoolExecutor(4) as p:
    for j,e in p.map(one,[(t,n) for n in N for t in('g2',)]):
        if e: print(j,e,flush=True)
open(S+'/out31/done2','w').write('x')
