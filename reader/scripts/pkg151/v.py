from lib import *
from freesail.world import knowledge
import re
road=sys.argv[1]; kept=sys.argv[2]=='kept'
print('=== V',road,'each captain keeps one' if kept else 'nothing kept')
if kept: w,v,h=two_frigates()
else:
    w=kbs.hove_to_world(); D.set_brief(w,"quiet-passage",source="t")
    for x in(kbs.LYNX,'ship "Lynx": order heave to for a watch'): w.world_order(x,'the director')
    w.run(125); v,h=K.station_world(w,"Lynx")
us=w.players
import freesail.world.things as TH
for x in('aboard: a letter for Rochefort, on the cabin table, sealed: "OURS-R."','aboard: a letter from the consul to the captain, in the hold: "OURS-C."','aboard: a brass telescope, on the cabin table',
  'aboard the Lynx: a letter for Lisbon, on the cabin table, sealed: "HERS-L."','aboard the Lynx: a letter from the bishop to the captain, in the hold: "HERS-B."','aboard the Lynx: a silver watch, on the cabin table'):
    r=w.world_order(x,'the director'); 
    if r.data.get('result')!='done': print('   ?',x,r.text[:200])
def st(): return [(t.name if hasattr(t,'name') else t.id,t.place,t.spot,t.keeper,(t.keeper_home or '')[-12:],(str(t.hull) or '')[-12:]) for t in TH.things_of(w)]
Q=['read the letter','read the letter for Rochefort','read the letter for Lisbon','read the letter from the bishop','read the letter from the consul','read the letter from the admiral','take the letter','take the letter for Lisbon','take the letter from the consul','take the telescope','take the watch','read the first letter','read the second letter','open the letter','give the letter to the surgeon','give the letter for Lisbon to the captain','where is the letter','where am I']
ACT=h if road.startswith('hers') else us
def ask1(o):
    if ACT is us: r=w.submit(o)
    else:
        with w.as_hull(ACT): r=w.submit(o)
    print(f'   {o} -> [{r.kind}] {r.text[:520]}')
print('   on his own deck:'); ask1('read the letter')
if road in('ourboat',): print('  ',us and w.submit('go to the boat').text[:100]); w.run(90)
if road=='hersboat':
    with w.as_hull(h): print('  ',w.submit('go to the boat').text[:100])
    w.run(90)
if road=='ourvisit':
    print('  ',w.submit('send the boat to the Lynx with the captain').text[:150]); print('   there',wait(w,lambda: knowledge.players_person(w).hull==h.id and not us.dealings.boat.away))
if road=='hersvisit':
    c=h.people.captain; goes(w,'Lynx',c.name,'the frigate'); print('   there',wait(w,lambda: c.hull==us.id and not h.dealings.boat.away))
print('   ',st())
for o in Q: ask1(o)
w.run(20); print('   after',st())
if road.endswith('visit'):
    for o in('go to the cabin','read the letter','take the letter','take the telescope','take the watch','take the letter for Rochefort','take the letter for Lisbon','read the letter for Rochefort','read the letter for Lisbon'): ask1(o); w.run(5)
    print('   after the cabin',st())
    with w.as_hull(us if ACT is h else h): print('   the other captain:',w.submit('the people').text[:10]); print('      ',w.submit('read the letter').text[:400])
    for o in('give the letter to the captain','the people'): ask1(o)
    w.run(5); print('   last',st())
