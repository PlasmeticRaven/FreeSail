import subprocess,concurrent.futures as cf,os
S='SCRATCH'; G=['speck','convoy-six','squadron','encounter','naval-cruise','merchant-schooner-plymouth']
def run(t,*a): r=subprocess.run([f'{S}/v311b/bin/python',f'{S}/play32.py',*a],cwd=f'{S}/{t}',env={**os.environ,'PYTHONHASHSEED':'0'},capture_output=True,text=True,timeout=1500); return r.stdout+r.stderr[-500:]
def game(g): return f'===== {g}\n'+''.join(run(s,'PLAY',g,s)+run('g2','READ',g,s) for s in('g0','g1'))
with cf.ThreadPoolExecutor(4) as p:
    for o in p.map(game,G): print(o,flush=True)
