import sys,os; sys.path.insert(0,os.getcwd())
import inspect; from tests import test_company_moved as M
from freesail.world import knowledge, things as TH
src=inspect.getsource(M.cutter_and_the_fly_taken_up) if hasattr(M,'cutter_and_the_fly_taken_up') else ''
# the letter is put on his cabin table and taken by his own order before he goes to the boat
real=M._wo
def wo(w,o,*a):
    r=real(w,o,*a)
    if o.startswith('command:'):
        real(w,'aboard: a letter of orders, on the cabin table, sealed: "Cruise off Ushant."'); w.run(5)
        for x in('go to the cabin','take the letter','come on deck'): e=w.submit(x); print('  ',x,'|',e.kind); w.run(5)
        print('  before:',[p for p in w.people.describe() if 'letter' in p])
    return r
M._wo=wo
w,cutter,hull,me=M.cutter_and_the_fly_taken_up()
print('  he is',me.name,me.id,me.home,me.hull,'| the thing',[(t.name,t.keeper,t.keeper_home) for t in w.registry.things])
for x in('the people','read the letter','open the letter','give the letter to the mate','put the letter on the cabin table'):
    e=w.submit(x); t=e.text; print('  ',x,'|',e.kind,'|',(' '.join(s for s in t.split('. ') if 'letter' in s or me.name in s) if x=='the people' else t)[:260]); w.run(5)
