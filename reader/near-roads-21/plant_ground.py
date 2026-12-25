import sys,re
f='data/charts/features/portugal.yaml'; s=open(f).read(); j=s.index('- id: belem-road\n'); k=s.index('bottom: ',j); e=s.index('\n',k); open(f,'w').write(s[:k]+'bottom: "'+sys.argv[1]+'"'+s[e:])
