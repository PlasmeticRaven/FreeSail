# a player at the console, typed at through a pty. play.py <scenario file> <transcript> [console flags --] line line ... ; a bare number is `tick N`
import sys,os,pty,subprocess,time,select,re
sc,out=sys.argv[1:3]; rest=sys.argv[3:]; flags=[]
if '--' in rest: i=rest.index('--'); flags,rest=rest[:i],rest[i+1:]
m,s=pty.openpty(); e=dict(os.environ,PYTHONUNBUFFERED='1',TERM='dumb',COLUMNS='400')
p=subprocess.Popen([sys.executable,'-m','freesail.ui.console','--scenario',sc,'--time','1','--saves',os.environ['S']+'/pl/saves',*flags],stdin=s,stdout=s,stderr=s,env=e,close_fds=True); os.close(s)
T=open(out,'w'); buf=''
def rd(quiet,most):
    global buf; t0=last=time.time(); g=''
    while time.time()-t0<most and time.time()-last<quiet:
        if select.select([m],[],[],0.1)[0]:
            try: b=os.read(m,65536).decode('utf8','replace')
            except OSError: break
            g+=b; last=time.time()
    T.write(g.replace('\r','')); T.flush(); return g
def say(l): os.write(m,(l+'\n').encode())
g=rd(2.5,60); say('hold'); rd(.6,5)
n=0
PT='N,NbE,NNE,NEbN,NE,NEbE,ENE,EbN,E,EbS,ESE,SEbE,SE,SEbS,SSE,SbE,S,SbW,SSW,SWbS,SW,SWbW,WSW,WbS,W,WbN,WNW,NWbW,NW,NWbN,NNW,NbW'.split(',')
W={'a':1,'one':1,'two':2,'three':3,'four':4,'five':5,'six':6,'seven':7,'eight':8,'nine':9,'ten':10}
def cables(t):
    n=W.get(t.split()[0],0)+(0.5 if 'half' in t else 0); return n*(1 if 'cable' in t else 10)
def close(want,most):   # steer for the Raven by the bearing the game gives, till she is within so many cables
    for k in range(most):
        say('a sail in sight'); g=rd(.7,20); q=re.search(r'the Raven, [^.]*?bearing ([A-Z]+(?: by [A-Z])?), distant ([a-z ]+?),',g)
        if q:
            if cables(q[2])<=want: return
            d=PT.index(q[1].replace(' by ','b'))*11.25; o=(d-315+180)%360-180
            if abs(o)<67: d=(315-68)%360 if o<0 else 23
            say(f'steer {d:.0f}'); rd(.6,20)
        say('tick 180'); t0=time.time(); g=''
        while 'Advanced ' not in g and time.time()-t0<300: g+=rd(.5,20)
for l in rest:
    if l.startswith('!close'):
        T.write(f'\n>>>>> (steering for the Raven till within {l.split()[1]} cables)\n'); close(float(l.split()[1]),int(l.split()[2])); continue
    T.write(f'\n>>>>> {l}\n')
    if l.isdigit():
        say(f'tick {l}'); t0=time.time(); g=''
        while 'Advanced ' not in g and time.time()-t0<500: g+=rd(.5,20)
    else: say(l); rd(.7,20)
say('quit'); rd(1,5); p.kill()
