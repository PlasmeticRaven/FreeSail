import json
O='SCRATCH/out31/rd-'; D={t:json.load(open(O+t+'.json')) for t in('g0','g1','g2')}
for k in D['g2']:
    s=k[:2]; a,b=D[s][k],D['g2'][k]; print(k,b[0],'| to the byte',a[1]==b[1],'| ten minutes on',a[2]==b[2],'| as never saved',b[2][:2]==b[3])
