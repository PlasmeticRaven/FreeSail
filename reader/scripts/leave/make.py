# RUN ON THE OLDER TREE (10afb4b7): games by typed orders alone, saved. make.py <case> <file>
import sys,os; sys.path.insert(0,os.getcwd())
from freesail.agents import Fake,Harness,SamplingPolicy,call,reply
from freesail.agents.agent import officer
from freesail.core import replay
from tests.test_between_hulls import hove_to_world
case,out=sys.argv[1:3]; T=lambda e:' '.join(str(e.text).split())[:420]
sch=case.startswith('s')
if sch:
    import tests.test_brains as TB
    w=TB.make_world(7,'data/ships/topsail-schooner.yaml',TB.Scenario(start_time=__import__('datetime').datetime(1805,6,12,10,0),wind_from_deg=270.0,wind_speed_kn=14.0,gustiness=0.0,variability=0.0,position={'lat_deg':49.5,'lon_deg':-5.5},region='channel-west',ports=['falmouth','plymouth','brest'],nation='britain')); w.submit('heave to'); w.run(120)
else: w=hove_to_world()
w.record_driver('routine','driver.book','The book of standing orders begins empty.')
kind='frigate' if case.startswith('z') else 'merchant brig'
w.world_order(f'ship: a {kind} "X" of Britain at 49 30 N 5 29 W, bound for Falmouth'); w.world_order('ship "X": intent bound for Falmouth'); w.run(61); b=w.vessels.find('X'); x=b.crew
print(T(w.world_order('ship "X": order heave to for a day'))); me=w.people.captain; hc=x.people.captain
h=Harness(x,officer(SamplingPolicy.in_lockstep(600,'notable','urgent'),world=x),Fake([],when_done=reply("",call("stand_by",until="eight bells"))),save=lambda a,b:None); h.model_name,h.door='the fake','runner'; h.start(); w.run(60)
def say(t):
    e=w.submit(t); print('  >',f'[{w.own.ship.name}]',t,'=>',e.kind,T(e)); return e
def until(f,n=160):
    for _ in range(n):
        w.run(30)
        if f(): return True
    print('  !! not done'); return False
away=lambda: any(q.dealings.boat.away for q in(w.players,x) if getattr(q,'dealings',None))
def visit(): say(f'send the boat to the X with {me.name}'); until(lambda:str(me.hull)==str(x.id) and not away()); w.run(60)
def home():
    for t in ('go to the boat','come aboard',):
        e=say(t); w.run(120); print('   me',me.hull,me.where)
    say('come alongside the Amazon'); w.run(900); say('go aboard'); until(lambda:str(me.hull)==str(w.players.id) and not away()); w.run(60)
def follow(n): w.follow(n); print('  following',w.own.ship.name)
G='you may heave to'; G2='you may tack ship'
c=case.lstrip('zs'); print('ids: mine',me.id,me.name,'| hers',hc.id,hc.name)
if c=='visit': visit(); say(G); say('tell the officer of the watch to set the royals')
elif c=='own': follow('X'); say(G)
elif c=='both': follow('X'); say(G2); follow('the ship'); visit(); say(G)
elif c=='both5': follow('X'); say(G2); w.run(5); follow('the ship'); visit(); say(G)
elif c=='offthen':   # one second: off in the boat, and then a word to her officer
    say(f'send the boat to the X with {me.name}'); print('   me',me.hull,me.where,me.aboard); follow('X'); say(G)
elif c=='offrun':    # the same, ten seconds after the boat went
    say(f'send the boat to the X with {me.name}'); w.run(10); print('   me',me.hull,me.where,me.aboard); follow('X'); say(G)
elif c=='busyboth':   # as `both`, with another order to our own ship first in that second
    say('heave the log'); follow('X'); say(G2); follow('the ship'); visit(); say(G)
elif c=='busysent':   # another order first, then the boat, then the word, in one second
    say('heave the log'); say(f'send the boat to the X with {me.name}'); follow('X'); say(G)
elif c=='offtold':    # off in the boat, and in that second a `tell`
    say(f'send the boat to the X with {me.name}'); follow('X'); say('tell the officer of the watch to set the royals')
elif c=='offlate':    # off in the boat; in that second an order more to our own ship, and then the word
    say(f'send the boat to the X with {me.name}'); say('heave the log'); follow('X'); say(G)
elif c=='gig':        # following her a word; then down into our own boat, in one second
    follow('X'); say(G2); follow('the ship'); say('go to the boat'); print('   me',me.hull,me.where)
elif c=='gigthen':    # down into our own boat, and then the word
    say('go to the boat'); print('   me',me.hull,me.where); follow('X'); say(G)
elif c=='comeback':   # aboard her, asks for her boat home; and a word in the same second
    visit(); say('come aboard'); say(G)
elif c=='home': visit(); say(G); home()
elif c=='homeown': visit(); home(); follow('X'); say(G)
elif c=='dine':       # her captain asked to dinner in our boat, and sent home in it; then a word from our own deck
    say(f'send the boat to the X for {hc.name}'); until(lambda:str(hc.hull)==str(w.players.id) and not away()); w.run(600)
    say(f'send the boat to the X with {hc.name}'); until(lambda:str(hc.hull)==str(x.id) and not away()); w.run(60); follow('X'); say(G); say('tell the officer of the watch to set the royals')
elif c=='dineback':   # the same, but the word given first and then the dinner
    follow('X'); say(G); follow('the ship'); say(f'send the boat to the X for {hc.name}'); until(lambda:str(hc.hull)==str(w.players.id) and not away()); say(f'send the boat to the X with {hc.name}'); until(lambda:str(hc.hull)==str(x.id) and not away())
elif c=='takeown': follow('X'); say(G); say(G2); say('you may not heave to')
elif c=='takevisit': follow('X'); say(G); follow('the ship'); visit(); say('you may not heave to')
elif c=='none': visit(); say('where am I')
elif c=='ours': pass
w.run(120); print('  her captain in',hc.hull,'| me',me.hull,'| leave',[str(g) for g in h.agent.grants],'told',list(h.agent.told)); replay.save_to_file(w,out); print('SAVED',w.clock.tick)
