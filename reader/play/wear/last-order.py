"""Anchored in Carrick Road, the wind north: `get under way`, and as the hands cat the anchor one course and then another. Which does she steer? last-order.py KP 'FIRST' 'SECOND' [GAP]"""
import sys; KP,a,b=sys.argv[1:4]; gap=int(sys.argv[4]) if len(sys.argv)>4 else 45; exec(open(KP+'/round.py').read().split("if __name__=='__main__':")[0])
w=world('falmouth',0,0,'',pos='50 09.79 N 5 02.07 W',heading=0,orders=('let go the best bower',),speed=0,start='1805-06-14T10:00'); w.run(900); w.submit('get under way')
while w.at_anchor: w.run(15)
w.run(215); t=w.clock.tick; print('>',a,'|',w.submit(a).text[:170]); w.run(gap); print('>',b,'|',w.submit(b).text[:170])
while not any(e.kind=='evolution.done_already' and e.tick>t for e in w.log) and w.clock.tick<t+900 and not aground(w): w.run(5)
w.run(180); from freesail import units
for e in w.log:
    if e.tick>=t and ('tack' in e.text.lower() or 'not wanted' in e.text or e.kind in('ship.wore','helm.steady','ship.aground')): print('  ',e.tick,e.kind,e.text[:170])
print('   helm is given',units.point_name(w.ship.dyn.target_heading),w.ship.dyn.helm_mode,'her head',units.point_name(w.ship.heading),'goings about waiting',[i.evo.id for i in w.ship.extra['evolutions'].instances if i.evo.id in('tack','wear')])
