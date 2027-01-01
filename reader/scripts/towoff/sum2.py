import re,glob,collections,sys
rows=[]
def rd(d):
    o={}
    for f in glob.glob(d+'/n.*'):
        for l in open(f):
            m=re.match(r'RES (\S+) (\S+) (\S+) (\S+) (\d+) (\S+) (\d+) alone (\S+) tow (\S+) (REF|ok) endA (\S+) endT (\S+) again (\d+) (\d+) deeper by (\[.*?\]) \|(.*)',l)
            if m: r=m.groups(); o[r[:7]]=r
    return o
old,new=rd(sys.argv[1]),rd(sys.argv[2]); C=collections.Counter(); L=[]
for k,r in new.items():
    al,t=r[7],r[8]; c='REF' if r[9]=='REF' else 'neither' if al==t=='None' else 'left' if t=='None' else 'only' if al=='None' else 'sooner' if int(t)<int(al) else 'same' if al==t else 'later'; C[c]+=1
    if c in('sooner',): L.append(int(al)-int(t))
    C['againA']+=int(r[12]); C['againT']+=int(r[13]); C['ended aground A %s T %s'%(r[10],r[11])]+=1
    if c in('REF','left','later'): print(c,r[:9],r[14],r[15][-150:] if c=='REF' else '')
    if r[10]=='False' and r[11]=='True': print('  WORSE END',r[:14],'| before',old.get(k,[0]*14)[8:14])
L.sort(); print(len(new),dict(C),'median sooner',L[len(L)//2] if L else None,'missing from old',len([k for k in new if k not in old]))
