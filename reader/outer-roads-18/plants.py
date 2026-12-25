# plants in a throwaway copy of 61e0a200: python plants18.py NAME
import sys
n=sys.argv[1]; ST='data/charts/features/strait.yaml'; T='tests/test_ports.py'
def sub(f,a,b): s=open(f).read(); assert s.count(a)==1,(n,s.count(a)); open(f,'w').write(s.replace(a,b))
def mark(i,name,la,lo): s=open(ST).read(); j=s.index('  - id: tangier-bay-mouth'); open(ST,'w').write(s[:j]+f'  - id: {i}\n    kind: road\n    name: {name}\n    lat_deg: {la}\n    lon_deg: {lo}\n    height_m: 0\n    source: "x"\n    says: "x"\n\n'+s[j:])
G=('gibraltar-bay-mouth','the mouth of the bay off Europa',36.108,-5.368); A=('tarifa-offing','off the Isle of Tarifa',35.995,-5.585)
def line(k,i): s=open(f'data/ports/{k}.yaml').read(); j=s.index('outer_road:\n')+12; open(f'data/ports/{k}.yaml','w').write(s[:j]+f'  feature: {i}\n'+s[j:])
{'gibraltar-marked-and-named':lambda:(mark(*G),line('gibraltar',G[0])),
 'gibraltar-marked-only':lambda: mark(*G),
 'gibraltar-named-only':lambda: line('gibraltar',G[0]),
 'tarifa-marked-only':lambda: mark(*A),
 'gibraltar-marked-by-another-name':lambda: mark('europa-offing','the offing of Europa',36.108,-5.368),
 'malaga-lost':lambda: sub('data/ports/malaga.yaml','  feature: malaga-offing\n','') or sub('data/charts/features/mediterranean-west.yaml','  name: off the mole of Málaga\n','  name: the offing of Malaga town\n'),
 'syracuse-depth-in-the-file':lambda: sub('data/ports/syracuse.yaml','depth_fathoms: 28','depth_fathoms: 20'),
 'ceuta-put-on-the-list':lambda: sub(T,'{"gibraltar", "tarifa"}','{"gibraltar", "tarifa", "ceuta"}'),
 'mooring-misspelt':lambda: sub('data/ports/la-rochelle.yaml','feature: la-rochelle-harbour','feature: la-rochelle-harbur')}[n]()
