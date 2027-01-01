"""The captain stops the pilot as she wears toward the mud. stop.py K DIR TICK 'ORDER;ORDER'"""
import sys; K,D,t,orders=sys.argv[1:5]; exec(open(K+'/round.py').read().split("if __name__=='__main__':")[0]); from freesail.core import replay; from freesail.api.session import ship_factory; from pathlib import Path
w,_=replay.load_report(Path(f'{D}/stop-{t}.json'),ship_factory); n=len(list(w.log)); t0=w.clock.tick; ans=[]
for o in orders.split(';'):
    if o.startswith('+'): w.run(int(o[1:])); continue
    e=w.submit(o); ans.append(f'{o} -> {e.kind}: {e.text[:150]}')
for k in range(60):
    w.run(60)
    if aground(w): break
print(f"## at {t}: {orders} => {'AGROUND '+str((w.clock.tick-t0)//60)+' min after' if aground(w) else 'AFLOAT an hour on, '+('at anchor' if w.at_anchor else 'under way')+f', water {depth(w)} m'} | pilot conns {w.dealings.conn}"); [print('     ',a) for a in ans]
if 'show' in sys.argv: [print('      ',e.tick,e.kind,e.text[:230]) for e in list(w.log)[n:] if e.kind.startswith(('helm.order','port.','ship.','order')) or 'pilot' in e.text]
