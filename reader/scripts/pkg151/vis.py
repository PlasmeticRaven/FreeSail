from lib import *
from freesail.world import knowledge
who=sys.argv[1]
w=kbs.hove_to_world(); D.set_brief(w,"quiet-passage",source="t")
for x in(kbs.LYNX,'ship "Lynx": order heave to for a watch'): w.world_order(x,'the director')
w.run(125); v,h=K.station_world(w,"Lynx"); us=w.players
for x in('aboard the Lynx: a letter for Lisbon, on the cabin table, sealed: "HERS-L."','aboard: a letter for Rochefort, on the cabin table, sealed: "OURS-R."','aboard the Lynx: a letter from the bishop to the captain, in the hold: "HERS-B."','aboard: a letter from the consul to the captain, in the hold: "OURS-C."'): assert w.world_order(x,'the director').data.get('result')=='done'
def q(*os_):
    for o in os_:
        if who=='ours': r=w.submit(o)
        else:
            with w.as_hull(h): r=w.submit(o)
        t=r.text.replace("Order not carried out","ONCO").replace("nothing of the ship's changed","NC"); print(f'   {o} -> {t[:520]}')
print('## on the own deck',who); q('read the letter','read the first letter','read the second letter')
q('go to the boat'); w.run(90); print('## in the boat'); q('read the letter','read the first letter','read the second letter','open the last letter','read the third letter')
if who=='ours': w.submit('come aboard'); w.run(400); w.submit('send the boat to the Lynx with the captain'); print('   there',wait(w,lambda: knowledge.players_person(w).hull==h.id and not us.dealings.boat.away))
else:
    q('come aboard'); w.run(400); c=h.people.captain; goes(w,'Lynx',c.name,'the frigate'); print('   there',wait(w,lambda: c.hull==us.id and not h.dealings.boat.away))
print('## visiting'); q('read the letter','read the first','read the letter','read the first letter','read the second letter','read the third letter','read the last letter','give the third letter to the surgeon')
q('go to the cabin'); w.run(20); print('## in the cabin of the ship visited'); q('read the letter','read the first letter','take the letter','read the letter','read the other letter','read the first letter','the people'); print('  ',letters(w))
