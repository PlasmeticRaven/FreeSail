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
for l in rest:
    T.write(f'\n>>>>> {l}\n')
    if l.isdigit():
        say(f'tick {l}'); t0=time.time(); g=''
        while 'Advanced ' not in g and time.time()-t0<500: g+=rd(.5,20)
    else: say(l); rd(.7,20)
say('quit'); rd(1,5); p.kill()
