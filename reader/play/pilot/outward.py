"""In under the pilot, anchored, the wind shifted a quarter of an hour after, and ten minutes after that `let the pilot take her out`, he being aboard still.
   outward.py K PORT IN_WIND OUT_WIND HOUR SHIFT_AT(HH:MM) [back=MIN] [save=PREFIX@MIN,..]"""
import sys; K,port,inw,outw,hour,shift=sys.argv[1:7]; kw=dict(a.split('=') for a in sys.argv[7:]); exec(open(K+'/round.py').read().split("if __name__=='__main__':")[0].replace("dict(at='1805-06-15T00:00',from_deg=inw,knots=kn),dict(at='1805-06-15T02:00',from_deg=outw,knots=kn)","dict(at=SH[0],from_deg=inw,knots=kn),dict(at=SH[1],from_deg=outw,knots=kn)"))
from datetime import datetime,timedelta; s=datetime.fromisoformat('1805-06-14T'+shift); SH=[s.isoformat()[:16],(s+timedelta(minutes=5)).isoformat()[:16]]
w=world(port,float(inw),float(outw),'',start=f'1805-06-14T{hour}:00'); come_in(w,port,7)
if not w.at_anchor and not aground(w) and w.dealings.pilot is not None: say(w,'come to an anchor'); until(w,lambda w:w.at_anchor or aground(w),.7)
where(w,'ANCHORED'); a0=w.clock.ship_time; until(w,lambda w:w.clock.ship_time>=max(a0,s)+timedelta(minutes=10),5,every=0); read(w,'the wind'); read(w,'the pilot'); read(w,'ask the pilot when the tide serves')
p0=w.position; t0=w.clock.tick; e=say(w,'let the pilot take her out'); ok=e.kind!='order.rejected'; import math
saves=[x.split('@') for x in kw.get('save','').split(',') if x]; far=0
for k in range(12*60):
    for pre,m in saves:
        if k==int(m):
            from freesail.core import replay; replay.save_to_file(w,f'{pre}-{m}.json'); print('   SAVED',m,w.log.digest()[:16],'tick',w.clock.tick)
    if kw.get('back') and k==int(kw['back']): break
    if k and k%30==0: read(w,'the pilot')
    w.run(60); show(w)
    if k%30==29: where(w)
    if aground(w) or any(x.kind=='port.pilot_conn' and x.tick>=t0 and 'out by' in x.text for x in w.log): break
    if not w.dealings.conn and k>3: print('   he has not the conn'); break
where(w,'END'); print('   lines he spoke',sum(1 for x in w.log if x.tick>=t0 and x.text.startswith('The pilot')))
if kw.get('back'):
    read(w,'the wind'); say(w,'I have the conn'); 
    for x in (kw.get('then') or 'heave to;tick;fill and stand on;steer south;tick').split(';'):
        if x=='tick': until(w,lambda w:aground(w),.34,every=0); where(w)
        else: say(w,x.replace('_',' '))
out=any(x.kind=='port.pilot_conn' and x.tick>=t0 and 'out by' in x.text for x in w.log)
print('RESULT out',port,'wind',outw,'given at',(w.clock.ship_time-timedelta(seconds=w.clock.tick-t0)).strftime('%H:%M'),'AGROUND' if aground(w) else 'OUT' if out else 'AT ANCHOR' if w.at_anchor else 'under way',f'after {(w.clock.tick-t0)//60} min','digest',w.log.digest()[:12])
