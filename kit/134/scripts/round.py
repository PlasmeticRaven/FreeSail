import math,glob,yaml
from freesail import units
off=[]
for f in glob.glob('data/ports/*.yaml'):
    d=yaml.safe_load(open(f)); d=d if isinstance(d,dict) else {}; pi=d.get('pilot') or {}; pi=pi if isinstance(pi,dict) else {}; c=pi.get('course_out_deg')
    if c is None: continue
    c=float(c); i=units.nearest_point_index(math.radians(c)); o=(c-i*11.25+180)%360-180; q=round(c/2.8125)*2.8125
    off.append((round(abs(o),1),f.split('/')[-1][:-5],c,units.point_name(math.radians(c)),round(abs(c-q),1)))
off.sort(reverse=True)
print(len(off),*(f"over {n}: {sum(1 for x in off if x[0]>n)}" for n in (1,1.4,2,3,4,5))); print(off[:16]); print([x for x in off if x[1] in('falmouth','plymouth','portsmouth')])
c=158;print(units.point_name(math.radians(158)),units.nearest_point_index(math.radians(158))*11.25)
