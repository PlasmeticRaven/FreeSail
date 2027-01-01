from lib import *
import freesail.world.things as TH
print('=== ORD the consort\'s letters made before ours, our captain on his own deck, then in his boat, then visiting; then her captain')
w=kbs.hove_to_world(); D.set_brief(w,"quiet-passage",source="t")
for x in(kbs.LYNX,'ship "Lynx": order heave to for a watch'): w.world_order(x,'the director')
w.run(125); v,h=K.station_world(w,"Lynx"); us=w.players
for x in('aboard the Lynx: a letter for Lisbon, on the cabin table, sealed: "HERS-L."','aboard the Lynx: a letter from the bishop to the captain, in the hold: "HERS-B."','aboard: a letter for Rochefort, on the cabin table, sealed: "OURS-R."','aboard: a letter from the consul to the captain, in the hold: "OURS-C."'):
    assert w.world_order(x,'the director').data.get('result')=='done',x
def q(o):
    r=w.submit(o); print(f'   {o} -> {r.text[:330]}')
def ords():
    for o in('read the letter','read the first','read the letter','read the first letter','read the second letter','take the first letter','read the last letter','give the first letter to the surgeon','open the first letter'): q(o)
ords()
print(' -- cabin'); q('go to the cabin'); w.run(20); q('take the letter'); q('read the first letter'); q('read the other letter'); q('read the last letter'); q('come on deck')
if len(sys.argv)>1:
    print(' -- with one kept, in the boat'); w.submit('go to the boat'); w.run(90); ords()
