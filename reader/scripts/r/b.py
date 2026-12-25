import os; src=open(os.environ['S']+'/r/a.py').read(); exec(src[:src.index("SC=dict(")])
from freesail.core.events import Severity
URG='needs|person|urgent|order.rej|captain'
def alarm():
    "asleep below; a real danger by the World's own line"
    g=at_sea(ship,20,0); g.run(3600*3); g.T('sleep'); g.run(600); g.W('asleep')
    print('   -- "tell"/"call" from the deck'); 
    for x in('the officer calls',): pass
    g.w.record(Severity.URGENT,'lookout.breakers','Breakers right ahead!'); g.run(120); g.W('two minutes after an urgent line')
    g.w.record(Severity.URGENT,'lookout.breakers','Breakers close aboard!'); g.T('put her about'); g.W('the order'); g.T('come on deck','put her about')
def lun():
    g=at_sea(ship,17,0,day=5); g.T('take a lunar'); g.W('taking'); g.run(300); g.T('the master','go below','come on deck','go below'); g.W('went below in it'); g.run(1200); g.W('clearing'); g.T('the master'); g.run(4200); g.W('done'); g.T('come on deck','go below'); g.run(600); g.T('take a lunar'); g.W('ordered from the cabin'); g.T('where am i','set the jib','the master'); g.run(5400); g.W('end'); g.T('come on deck')
def obs():
    g=at_sea(ship,11,50); g.T('go below','observe the sun'); g.run(420); g.T('observe the sun'); g.W('noon'); g.run(120); g.T('the master'); g.W(); g.T('write a letter to Mr Hale: x'); g.W('writing during the working?'); g.run(3600); g.W()
def wound():
    g=at_sea(ship); w=g.w; nm=w.people.captain.name
    for x in(f'aboard: {nm} is hurt','aboard: the captain is hurt'):
        e=w.world_order(x); print('  WO',x,'->',one(e.text)); 
        if e.data.get('result')=='done': break
    g.run(60); g.W('hurt'); g.T('how am i','go below to the surgeon'); g.W('to the surgeon'); g.T('where am i','set the jib','come on deck'); g.W('came up undressed'); g.T('go below to the surgeon'); g.run(7200); g.W('dressed?'); g.T('where am i','come on deck','go below to the surgeon'); g.W('dressed already'); g.T('where am i','set the jib','come on deck','set the jib'); g.W()
def grave():
    g=at_sea(ship); w=g.w; nm=w.people.captain.name
    e=w.world_order(f'aboard: {nm} is badly hurt'); print('  WO',one(e.text)); g.run(5400); g.W('collapsed?'); g.T('where am i','come on deck','set the jib'); g.run(7200); g.W('later'); g.T('come on deck','where am i','set the jib'); g.W()
def forgot():
    "below, a day, by the driver"
    g=at_sea(ship,10); g.T('go below'); g.run(24*3600,show='urgent|captain|person|command|ground|needs'); g.W('a day after'); g.T('where am i','who has the deck','how am i','come on deck'); g.W()
def cond():
    g=at_sea(ship); g.T('go below','standing order "m": when the master is on deck then heave the log','standing order "n": when the master is below then heave the log'); g.run(300,show='standing|log'); g.T('standing orders','draft a book "x": y'); g.run(900,show='standing'); g.T('standing orders','come on deck'); g.run(300,show='standing'); g.T('standing orders')
SC=dict(alarm=alarm,lun=lun,obs=obs,wound=wound,grave=grave,forgot=forgot,cond=cond)
try: SC[which]()
except Exception: traceback.print_exc(limit=5)
