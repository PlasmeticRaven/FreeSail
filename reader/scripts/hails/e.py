from lib import *
P=print
ck=make()
P('== 6. what the pages are sent')
for seated in(False,True):
    w=load(ck); told_officer(w); w.run(1)
    if seated: director(w,"a hail")
    d=Driver(w); d.hold(); shown=[]
    d._emit_shown=lambda x:shown.append((getattr(x,'kind',''),getattr(x,'text',str(x))))
    d._on_channel=lambda l:shown.append(('CHANNEL',l))
    from freesail.agents import director as DD; DD.listen(w,d._on_channel)
    w_sub=[]
    for t in(HAIL,"tell the officer of the watch speak that brig, if you please"):
        r=d.submit(t); w_sub.append(('REPLY',getattr(r,'text',str(r))[:300])); w.run(4)
    if seated and hasattr(DD,'hail_passed'): P('  ',D.direct(w,'say as the captain of the Nancy: "From Guernsey, sir."',by='the director')); w.run(3)
    P('director seated' if seated else 'no director')
    for x in w_sub: P('   ',x)
    P('   listeners fed',len(shown)); 
    for x in shown: P('   ',str(x)[:260])
    dd=str(w.log and [e.text for e in w.log])
    from freesail.world import knowledge as KN
    P('   the log a player hears, lines that name director/nobody/book:')
    from freesail.core.events import for_the_record
    for e in list(w.log):
        if any(k in e.text for k in('irector','nobody','book')) : P('     ',e.kind,'record-only' if for_the_record(e) else 'SHOWN',e.severity.name,e.text[:200])
