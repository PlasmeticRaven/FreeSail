"""The way in: inward.py K PORT WIND HOUR -> every line a player is told, and a RESULT"""
import sys; K,port,wind,hour=sys.argv[1:5]; exec(open(K+'/round.py').read().split("if __name__=='__main__':")[0])
w=world(port,float(wind),float(wind),'',start=f'1805-06-14T{hour}:00'); come_in(w,port,7)
if not w.at_anchor and not aground(w) and w.dealings.pilot is not None: say(w,'come to an anchor'); until(w,lambda w:w.at_anchor or aground(w),.7)
where(w,'DONE'); d=bearing_and_distance(w.position,w.ports.ports[port].anchorage.position)[1]/1852
print('RESULT in',port,wind,hour,'AGROUND' if aground(w) else 'ANCHORED' if w.at_anchor else 'under way','at',clock(w),f'{d:.1f} miles from the anchorage','digest',w.log.digest()[:12])
