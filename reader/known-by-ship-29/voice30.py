# may the director speak as the PLAYER, wherever the player is? never: voice30.py
import sys,os,io,contextlib; sys.path.insert(0,os.getcwd())
from freesail.world import knowledge
from tests.test_crews import hove_to_world
from tests import test_boat_command as B, test_company_moved as M
def ask(w,where):
    me=knowledge.players_person(w); e=w.world_order(f'say as {me.name}: I am the player.'); print('  ',where,'|',me.name,'in',me.hull,'| players',w.players.ship.name,'own',w.own.ship.name,'|',e.data.get('result'),'|',e.text[24:130])
w=B._made(); ask(w,'on his deck'); e=w.submit('go to the boat'); w.run(20); ask(w,'in his boat'); 
w=B._made(); e=w.submit('send the boat to the Nancy with the captain'); print('  ',e.kind,e.text[:110])
for _ in range(80):
    w.run(60)
    if str(knowledge.players_person(w).hull)==str(w.vessels.find('Nancy').id): break
ask(w,'gone to the brig'); w.run(300); ask(w,'later')
w,c,h,me=M.cutter_and_the_fly_taken_up(); ask(w,'in command of another'); e=w.world_order('say as Mr Bradley: Aye.'); print('   as her late master:',e.data.get('result'),e.text[24:120])
