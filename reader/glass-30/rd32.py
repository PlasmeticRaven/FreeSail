import sys,os,json; sys.argv=['x','NONE','x','x']; exec(open('SCRATCH/play32.py').read().split("if mode=='PLAY'")[0])
CW.rules_fingerprint=lambda *a:'x'
replay.rules_fingerprint=CW.rules_fingerprint
out={}
for g in('speck','convoy-six','squadron','encounter','naval-cruise','merchant-schooner-plymouth'):
    for src in('g0','g1'):
        w,r=replay.load_report(O+f'p32-{src}-{g}.json',ship_factory); a=st(w); w.run(600); out[src+g]=[r.how,a,st(w),json.load(open(O+f'p32-{src}-{g}.json.said'))[1][:2]]
json.dump(out,open(O+f'rd-{me}.json','w'))
