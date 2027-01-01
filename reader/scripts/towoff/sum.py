import re,glob,sys,collections
rows=[]
for f in glob.glob(sys.argv[1]+'/n.*'):
    for l in open(f):
        if not l.startswith('RES'): continue
        m=re.match(r'RES (\S+) (\S+) (\S+) (\S+) (\d+) (\S+) (\d+) alone (\S+) tow (\S+) (REF|ok) endA (\S+) endT (\S+) again (\d+) (\d+) deeper by (\[.*?\]) \|(.*)',l); rows.append(m.groups())
for b in('fal','ply'):
  for s in('cutter','frigate-36'):
    R=[r for r in rows if r[0]==s and r[1]==b]; c=collections.Counter(); 
    for r in R:
        al,t=r[7],r[8]
        if r[9]=='REF': c['refused'+('' if al==t else ' DIFFERS')]+=1; c['refused, floats alone']+=al!='None'; continue
        k='neither' if al==t=='None' else 'never, towed' if t=='None' else 'only towed' if al=='None' else 'sooner' if int(t)<int(al) else 'same' if t==al else 'later'
        c[k]+=1; c['again alone']+=int(r[12]); c['again tow']+=int(r[13])
        if k in('later','never, towed'): print('  !!',r)
    print(b,s,len(R),dict(c))
print('refused where deeper within a length by a foot or more:'); 
for r in rows:
    if r[9]=='REF':
        d=eval(r[14]); 
        if max(d[:3])>=.3: print('   ',r[:8],d,r[15][:0])
