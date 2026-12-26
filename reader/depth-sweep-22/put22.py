import re,yaml,glob,sys
P={"morlaix":(48.6705,-3.8822),"la-rochelle":(46.1503,-1.2420),"leghorn":(43.5629,10.2610)}
for k,(la,lo) in P.items():
    pf=f'data/ports/{k}.yaml'; s=open(pf).read(); d=yaml.safe_load(s); a=d['anchorage']; fid=a['feature']
    n=s
    for part in re.split(r'(?m)^(?=[a-z_]+:)',s):
        if re.search(rf'^  feature: {fid}\b',part,re.M): q=re.sub(r'(?m)^(  lat_deg: )-?[\d.]+',rf'\g<1>{la}',part); q=re.sub(r'(?m)^(  lon_deg: )-?[\d.]+',rf'\g<1>{lo}',q); n=n.replace(part,q)
    open(pf,'w').write(n)
    for f in glob.glob('data/charts/features/*.yaml'):
        t=open(f).read(); m=re.search(rf'(?m)^ *- id: {fid}$',t)
        if m:
            j=t.find('- id:',m.end()); j=j if j>0 else len(t); e=t[m.end():j]; e=re.sub(r'lat_deg: -?[\d.]+',f'lat_deg: {la}',e,1); e=re.sub(r'lon_deg: -?[\d.]+',f'lon_deg: {lo}',e,1); open(f,'w').write(t[:m.end()]+e+t[j:]); print(k,f)
