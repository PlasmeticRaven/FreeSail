import os; exec(open(os.environ['S']+'/r/lib.py').read())
which,ship=sys.argv[1],sys.argv[2]
print('########',which,ship)
def write():
    g=at_sea(ship); g.W('start')
    for x in('draft a book "the passage": We made the Lizard at noon.','write a letter to Mr Hale: all is well'):
        g.T(x); g.W('writing'); g.T('where am i','set the jib','the master','how am i'); g.run(900); g.W('done'); g.T('where am i','set the jib','the master','go below','come on deck'); g.W('up'); g.T('take in the jib')
    g.T('draft a book "two": A fair wind.'); g.run(120); g.T('go on deck'); g.W('left the writing'); g.run(900); g.W('later')
    g.T('go below'); g.T('write a letter to Mr Hale: again'); g.run(900); g.W('wrote from the cabin'); g.T('write in the log: fine weather','heave the log','send for the master'); g.run(180); g.W(); g.T('go to the hold','write a letter to Mr Hale: from the hold'); g.run(900); g.W('wrote from the hold'); g.T('come on deck','where am i')
def noon():
    g=at_sea(ship,11,20); g.T('go below'); g.W(); g.T('observe the sun'); g.run(1200); g.W('before noon'); g.T('where am i','the master','come on deck'); g.W('up in the sight'); g.T('go below'); g.W('down in the sight'); g.run(1800); g.W('after noon'); g.T('the master','where am i','the day\'s work','come on deck'); g.run(3600); g.W('on')
def lunar():
    g=at_sea(ship,16,0); g.T('take a lunar','take a sight for the longitude'); g.W('taking'); g.run(300); g.W(); g.T('go below'); g.W('went below in it'); g.run(1800); g.W(); g.T('where am i','the master','come on deck','go below'); g.T('take a lunar','take a sight for the longitude'); g.W('ordered from below'); g.run(5400); g.W('end'); g.T('where am i','come on deck','the master')
def sleep():
    g=at_sea(ship,20,0); g.run(3600*3); g.T('sleep'); g.W('turned in'); g.run(600); g.T('set the jib'); g.W('own order woke'); g.T('where am i','come on deck'); g.W(); g.T('sleep'); g.run(3600*4,show='needs|person'); g.W('4h'); g.T('how am i'); g.W('woke by asking'); g.T('sleep'); g.run(3600*9,show='needs|person'); g.W('rested?'); g.T('where am i','come on deck','sleep')
def called():
    g=at_sea(ship,20,0); g.run(3600*3); g.T('sleep'); g.run(600); g.W('asleep')
    from freesail.core.events import Severity
    g.w.record(Severity.URGENT,'lookout.breakers','Breakers right ahead!'); g.run(60); g.W('called'); g.T('where am i','set the jib')
    g.T('go below','sleep'); g.run(600); g.W('asleep from the cabin'); g.w.record(Severity.URGENT,'lookout.breakers','Breakers right ahead!'); g.run(60); g.W('called, turned in from the cabin'); g.T('come on deck')
def hurt():
    g=at_sea(ship); w=g.w
    print('  WO',one(w.world_order(f'person: {w.people.captain.name} wounded').text)); 
    for x in('hurt','a light wound','a splinter'): pass
    g.T('go below to the surgeon'); g.W('to the surgeon'); g.T('where am i','set the jib','come on deck'); g.W(); g.T('go below to the surgeon'); g.run(7200); g.W('dressed?'); g.T('where am i','come on deck','go below to the surgeon'); g.W('dressed already'); g.T('where am i','come on deck'); g.W()
SC=dict(write=write,noon=noon,lunar=lunar,sleep=sleep,called=called,hurt=hurt)
try: SC[which]()
except Exception: traceback.print_exc(limit=5)
