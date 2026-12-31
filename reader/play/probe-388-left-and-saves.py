exec(open('probe-388.py').read())
import io,contextlib
from freesail.agents import harness as H
def q(f):
    with contextlib.redirect_stdout(io.StringIO()): return f()
def rec(t,ans,why):
    for o in (t/'consent').glob('*'): 
        if 'second-door' in o.name: o.unlink()
    consent.Record(MODEL,'t','2026-10-24',ans,answer=why,drill='passed').write(t/'consent')
def last(b): return [e.text for e in b.g.world.log if e.kind.startswith('agent')][-1][:300]
def line(l,b): print('==',l,'\n   ',b.held(),'| phase',getattr(b.g.driver.desk.seat_at(OFFICER),'phase',None),'| first words:',b.brief[:230].replace('\n',' '),'\n    LAST:',last(b))
part=sys.argv[1]
if part=='L':
    # a no on record after the closing
    a=q(W); a.end('close'); b=q(lambda:W(a.t,load(a.save(),'checkpoint'),give=False)); rec(a.t,consent.NO,'No.'); b.sit(); line('closed; a no on record since',b)
    # left for good, elsewhere in the opened game
    a=q(W); a.end('close'); b=q(lambda:W(a.t,load(a.save(),'checkpoint'),give=False)); H.record_final_at_consent(b.g.world,'watcher',MODEL,'the opt_out tool','Enough.'); b.sit(); line('closed; left for good since, elsewhere',b)
    # opted out itself, then the game closed
    for final in (False,True):
        a=q(W); a.b.serve('opt_out',{'reason':'I would stop here.'}|({'final':True} if final else {})); print('   after opt_out',a.held(),last(a)[:200]); a.end('close'); print('   held over:',getattr(a.h.agent,'held_over',None)); b=q(lambda:W(a.t,load(a.save(),'checkpoint'),give=False)); b.sit(); line(f'opt_out (final={final}), then the game closed and opened',b)
    # came back, then left, then again
    a=q(W); a.end('close'); b=q(lambda:W(a.t,load(a.save(),'checkpoint'),give=False)); b.sit(); print('   back',b.held()); b.b.serve('opt_out',{'reason':'Enough for now.'}); b.end('itself'); b.sit(); line('back with all, then opt_out, seated once more',b)
    # opt out in play then the session ends of itself: kept?
    a=q(W); a.b.serve('opt_out',{'reason':'I would stop here.'}); a.end('itself'); s=a.g.driver.desk.seat_at(OFFICER); print('== opt_out, then its session ends: kept?',getattr(s,'kept_until',None),a.held())
elif part=='C':
    # the opened game: its yes gone, asked afresh, says yes
    a=q(W); a.end('close'); b=q(lambda:W(a.t,load(a.save(),'checkpoint'),give=False))
    for o in (a.t/'consent').glob('*'):
        if 'second-door' in o.name: o.unlink()
    b.sit(); line('closed; its record gone',b); r=b.b.serve('answer',{'text':'Yes.'}); print('   to a yes:',r[:160].replace('\n',' '),b.held(),b.g.driver.desk.seat_at(OFFICER).phase)
    a=q(W); a.end('itself')
    for o in (a.t/'consent').glob('*'):
        if 'second-door' in o.name: o.unlink()
    a.sit(); line('kept; its record gone',a)
elif part=='M':
    p=Path('/tmp/x152'); shutil.rmtree(p,ignore_errors=True); p.mkdir(); a=q(W); a.end('close'); f=a.save(); [shutil.copy(x,p/x.name) for x in a.t.glob('k*')]; (p/'v').write_text(a.g.world.log.digest()[:16])
    b=q(lambda:W(a.t,load(f,'checkpoint'),give=False)); q(b.sit); b.g.driver.tick(60); g=b.save('m'); [shutil.copy(x,p/x.name) for x in a.t.glob('m*')]; (p/'vm').write_text(b.g.world.log.digest()[:16]); print('made; closed',(p/'v').read_text(),'gone on',(p/'vm').read_text(),b.held())
elif part=='O':
    src=Path(sys.argv[2])
    for n,v in (('k','v'),('m','vm')):
        for road in ('checkpoint','replay'):
            t=Path(tempfile.mkdtemp()); [shutil.copy(x,t/x.name) for x in src.glob(n+'*')]
            try:
                w=load(t/f'{n}.json',road); b=q(lambda:W(t,w,give=False)); print('==',n,road,'digest',w.log.digest()[:16],'made',(src/v).read_text(),b.held())
                if n=='k': b.sit(); print('    seated',b.held()); print('   ',last(b))
            except Exception as e: print('==',n,road,type(e).__name__,str(e)[:400])
