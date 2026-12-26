import sys,shutil,subprocess
F=sys.argv[1]
for t,pl,fg in(('hA22',1,0),('hB22',0,1)):
    for f in(F,'data/ports/san-fiorenzo.yaml','data/ports/girgenti.yaml','data/charts/features/sicily.yaml'): shutil.copy('w22/'+f,t+'/'+f)
    for f in(F,'data/ports/san-fiorenzo.yaml'):
        s=open(t+'/'+f).read().split('\n')
        for i,l in enumerate(s):
            if '42.68930' in l:
                if pl: s[i]=l.replace('42.68930','42.6875'); s[i+1]=s[i+1].replace('9.29300','9.2900')
                if fg:
                    for j in range(i,i+6):
                        if s[j].strip()=='depth_fathoms: 8': s[j]=s[j].replace('8','10')
        open(t+'/'+f,'w').write('\n'.join(s))
