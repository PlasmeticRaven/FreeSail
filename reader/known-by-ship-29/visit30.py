import sys,os; sys.path.insert(0,os.getcwd())
from freesail.world import knowledge
from tests import test_boat_command as B
w=B._made()
for x in('aboard: a letter for Rochefort, on the cabin table, sealed: "R."','aboard: a letter from the consul to the captain, in the hold: "C."'): assert w.world_order(x).data['result']=='done'
print('  on deck |',w.submit('read the letter').text[25:200]); w.submit('send the boat to the Nancy with the captain')
for _ in range(80):
    w.run(60)
    if str(knowledge.players_person(w).hull)==str(w.vessels.find('Nancy').id): break
print('  aboard the Nancy, own',w.own.ship.name,'|',w.submit('read the letter').text[25:200])
