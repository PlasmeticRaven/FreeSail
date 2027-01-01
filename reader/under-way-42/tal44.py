import json,glob,sys
P={}
for f in glob.glob('out44/wt-*.json'):
    t=f.split('wt-')[1].split('-')[0]
    for k,v in json.load(open(f)).items(): P.setdefault(k,{})[t]=v
T=sys.argv[1:] or ['b0','b1']
print('games',len(P),{t:sum(v[t]['end']=='AGROUND' for v in P.values() if t in v) for t in T},{t:('not under way',sum(v[t]['end']=='not under way' for v in P.values() if t in v)) for t in T})
for k,v in sorted(P.items()):
    if len({v[t]['end'] for t in T if t in v})>1: print(k,{t:(v[t]['end'],v[t]['wind_off_bow_at_aweigh'],v[t]['cast_wind'],v[t]['made'],[x[10:75] for x in v[t]['lies']]) for t in T if t in v})
B=[v['b1'] for v in P.values() if 'b1' in v]
import statistics as s
g=[v['two_kn'] for v in B if v['two_kn']]; fc=[(v['fill'] or 0)-(v['cast'] or 0) for v in B if v['fill']]; print('cast to fill, s: median',s.median(fc),'least',min(fc),'most',max(fc),'at the ten minutes',sum(x>=595 for x in fc),'of',len(fc))
ab=[(v['cast'],v['fill']-v['cast']) for k,v in P.items() for v in [v['b1']] if v['fill'] and abs(v['cast_wind'] or 0)<100]; print('wind before or on the beam at cast: median',s.median(x[1] for x in ab),min(x[1] for x in ab),max(x[1] for x in ab),len(ab))
print('astern worst b0',min(v['b0']['astern'] for v in P.values()),'b1',min(v['b1']['astern'] for v in P.values()),'aback b0',sum(v['b0']['aback'] for v in P.values()),'b1',sum(v['b1']['aback'] for v in P.values()))
