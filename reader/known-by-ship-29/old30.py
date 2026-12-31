# (2) a save made on the trunk after the loss, and (3) one whose things have no keeper's ship: old30.py WRITE|READ
import sys,os,json,hashlib; sys.path.insert(0,os.getcwd()); S='SCRATCH/out29/'
sys.argv=[sys.argv[0],sys.argv[1]]; mode=sys.argv[1]
from freesail.core import replay; from freesail.api.session import ship_factory
from freesail.world import things as TH
from tests import test_known_by_their_ship as T
def sees(w): return dict(tick=w.clock.tick,things=[(t.name,t.keeper,t.keeper_home) for t in w.registry.things],visitors=[p for p in w.people.describe() if 'visitor' in p],kept=[p[:90]+p[-60:] for p in w.people.describe() if 'keeping' in p],n=len(w.registry.persons()),mate=w.submit('where is Mr Cannon').text[:120],read=w.submit('read the letter').text[:130],lost=w.registry.__dict__.get('lost_ships'))
def bare(p): # the keeper's ship taken off every thing in the file, as in a game from before it was written
    pass
if mode=='WRITE':
    w,h,m=T._mate_aboard_us(); e=w.world_order('aboard: a letter for Rochefort, on the cabin table, sealed: "R."'); w.run(5)
    for x in('go to the cabin','take the letter','come on deck'): w.submit(x); w.run(5)
    replay.save_to_file(w,S+'before-loss.json')
    w.vessels.find('Nancy').put_out(); w.run(130); replay.save_to_file(w,S+'after-loss.json'); print('trunk after',sees(w))
    w,v,h=T.hove_to_world(),None,None
    for x in(T.LYNX,'ship "Lynx": order heave to for a watch','aboard: a letter for Rochefort, on the cabin table, sealed: "R."'): w.world_order(x)
    w.run(125)
    for x in('go to the cabin','take the letter','come on deck'): w.submit(x); w.run(5)
    for t in w.registry.things: t.keeper_home=''
    replay.save_to_file(w,S+'no-home.json'); print('no home',sees(w))
else:
    for n in('after-loss','no-home'):
        w,r=replay.load_report(S+n+'.json',ship_factory); print(os.path.basename(os.getcwd()),n,r.how,sees(w)); w.run(600); print('   ten minutes on',w.log.digest()[:16],[(t.name,t.keeper,t.keeper_home) for t in w.registry.things])
        if n=='no-home': w.vessels.find('Lynx').put_out(); w.run(130); print('   her voyage over',sees(w)); 
        for x in('give the letter to the first lieutenant','take the letter from Mr Pearce','the people'): e=w.submit(x); w.run(5); print('     ',x,e.kind,e.text[:170] if x!='the people' else [s[-70:] for s in e.text.split('. ') if 'keeping' in s])
