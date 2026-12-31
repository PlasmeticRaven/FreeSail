exec(open('probe-388.py').read())
def jr(b):
    j=b.h.journal; e=getattr(j,'entries',None) or []; return [str(getattr(x,'text',x))[:200] for x in e if 'eated' in str(getattr(x,'text',x)) or 'closed' in str(getattr(x,'text',x)) or 'line was' in str(getattr(x,'text',x))][-2:]
for how in ('saved while seated','closed, then saved'):
    for road in ('checkpoint','replay'):
        for who in (MODEL,OTHER_MODEL):
            print('==',how,road,'SAME' if who==MODEL else 'ANOTHER')
            import io,contextlib
            with contextlib.redirect_stdout(io.StringIO()): a=W()
            if how.startswith('closed'): a.end('close')
            p=a.save(); b=W(a.t,load(p,road),give=False); print('   opened:',b.held()); b.sit(who); b.show('seated')
            print('      JOURNAL:',jr(b))
