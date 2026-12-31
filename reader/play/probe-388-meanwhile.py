exec(open('probe-388.py').read())
import io,contextlib
def q(f):
    with contextlib.redirect_stdout(io.StringIO()): return f()
part=sys.argv[1]
if part=='B':
    for words in (['I have the deck'],['you may not tack ship'],['you may not work the ship'],['the officer of the watch may not tack ship'],['stand down the officer of the watch'],['the ship is mine; I have the deck','you may not work the ship']):
        for road in ('checkpoint',):
            print('== opened, meanwhile:',words); a=q(W); a.end('close'); b=W(a.t,load(a.save(),road),give=False)
            for x in words: say(b,x)
            b.g.driver.tick(120); b.sit(); print('   had',a.held()['released'] and '', 'now',b.held()); print('   ',[e.text for e in b.g.world.log if 'takes the station again' in e.text][-1][-230:])
elif part=='A':
    for gone in ('itself','killed'):
        a=q(W); was=a.held(); n=len(a.g.world.log); a.end(gone); a.g.driver.tick(300); print('== A',gone,'same?',a.held()==was,'| log since:',[e.text[:110] for e in list(a.g.world.log)[n:] if e.kind.startswith('agent')],'| owner told:',[x for x in a.g.said if 'kept until' in x or 'session has ended' in x][-1:]); a.sit(OTHER_MODEL); a.sit(); a.show('back')
    for words in (['I have the deck'],['you may not tack ship'],['you may not work the ship'],['stand down the officer of the watch']):
        a=q(W); a.end('itself'); print('== A, kept, meanwhile',words); [say(a,x) for x in words]; a.g.driver.tick(60); a.sit(); print('   now',a.held(),'seatings',a.h.agent.seatings)
    a=q(W); a.end('itself'); d=a.g.driver.desk; s=d.seat_at(OFFICER)
    if NEW: d.time_is_up(s,s.kept_until)
    print('== A past thirty'); a.sit(); a.show('back')
