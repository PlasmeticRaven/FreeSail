import sys,re,difflib
a,b=[open(x).read().split('\n') for x in sys.argv[1:3]]
f=lambda s: re.sub(r"(Mr|Captain|Mr\.) [A-Z][\wéèáíóúñ.'-]+(, [a-z ]+)?",'X',s)
d=[l for l in difflib.unified_diff(list(map(f,a)),list(map(f,b)),n=0,lineterm='') if l[0] in '+-' and l[:3] not in('+++','---')]; print('##',sys.argv[3],len(a),'lines, other than names:',len(d)); [print('  ',x[:200]) for x in d[:8]]
