"""The next day: no pilot aboard. `get under way`, the pilot taken at his hail, and she is given to him. nextday.py K PORT IN_WIND OUT_WIND OUT_AT"""
import sys; K,port,inw,outw,at=sys.argv[1:6]; exec(open(K+'/round.py').read().split("if __name__=='__main__':")[0]); from datetime import datetime
w=world(port,float(inw),float(outw),at); come_in(w,port,7)
if not w.at_anchor and not aground(w): say(w,'come to an anchor'); until(w,lambda w:w.at_anchor or aground(w),.7)
where(w,'ANCHORED'); w.run(max(0,int((datetime.fromisoformat(at)-w.clock.ship_time).total_seconds()))); n=len(list(w.log)); where(w,'NEXT DAY'); read(w,'the wind'); read(w,'the tide'); read(w,'the pilot'); say(w,'let the pilot take her out'); say(w,'weigh anchor' if 'bare' in sys.argv else 'get under way'); t0=w.clock.tick; given=None; steered=False; C=dict(falmouth='S by E',plymouth='S by E',lisbon='W by S',brest='W by N')[port]
for k in range(8*60):
    if w.dealings.pilot is None and any(e.kind=='port.pilot_hail' and e.tick>t0 and w.clock.tick-e.tick<70 for e in w.log): say(w,'take the pilot')
    if w.dealings.pilot is not None and given is None: (say(w,'set plain sail') if 'bare' in sys.argv else None); say(w,'let the pilot take her out'); given=w.clock.tick; where(w,'GIVEN')
    if 'bare' not in sys.argv and not steered and not w.at_anchor and w.ship.dyn.u*1.944>1.5 and given is None: say(w,'steer '+C); steered=True
    w.run(60); show(w)
    if k%30==29: where(w)
    if aground(w) or any(x.kind in('port.pilot_conn','port.pilot_left') and x.tick>t0 and ('out by' in x.text or 'left her' in x.text) for x in w.log): break
where(w,'END'); out=any(x.kind in('port.pilot_conn','port.pilot_left') and x.tick>t0 and ('out by' in x.text or 'left her' in x.text) for x in w.log)
print('RESULT next day',port,'wind',outw,at[-5:],'AGROUND' if aground(w) else 'OUT' if out else 'AT ANCHOR' if w.at_anchor else 'under way','given' if given else 'NEVER GIVEN',f'{(w.clock.tick-(given or t0))//60} min after','digest',w.log.digest()[:12])
