from lib import *
import tests.test_company_moved as M
import freesail.world.things as TH
from freesail.world import command as CM, knowledge
from tests.test_ship_changed import _wo
old=len(sys.argv)>1
def L(w): return [(t.name,t.keeper,t.keeper_home,t.place) for t in TH.things_of(w) if t.is_letter]
rh=None
from freesail.world.people import Registry
real=Registry.rehome
def spy(self,person,hull_id,**k):
    print('   rehome',person.name,person.id,person.home,'->',hull_id); 
    return real(self,person,hull_id,**k)
Registry.rehome=spy
# the letter put in the world right before he takes her: by the world's order, and taken by order
sub=type(M.at_anchor_in('x')).submit if False else None
orig=M.at_anchor_in
def made(*a,**k):
    w=orig(*a,**k); r=w.world_order('aboard: a letter from the admiral to the captain, on the cabin table, sealed: "ORDERS."','t'); print('  ',r.text[:140])
    for o in('go to the cabin','take the letter','come on deck'): print('  ',w.submit(o).text[:120])
    w.run(5)
    if old:
        for t in TH.things_of(w): t.keeper_home=''
    return w
M.at_anchor_in=made
w,c,f,me=M.cutter_and_the_fly_taken_up()
print('   me',me.name,me.id,me.home,'| letters',L(w))
for o in('the people','read the letter','open the letter','read the letter','send for the mate','give the letter to the mate'): print('  ',o,'->',w.submit(o).text[:330])
c2=getattr(c.people,'captain',None); print('   the cutter\'s captain now',getattr(c2,'name',None),getattr(c2,'id',None))
for p in c.people.all[:4]: print('    ',p.name,p.id,c.people.keeping_words(p) if hasattr(c.people,'keeping_words') else '')
