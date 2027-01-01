import sys; M=sys.argv[1]; sys.argv=['x','none']
exec(open(__import__('os').environ['S']+'/bt/succ.py').read())
from tests.test_ports import CARRICK_ROAD,at_anchor_in
from tests.test_ground import FRIGATE
def sink(h): h.water.state.tons=1.25*h.water.founder_t(); 
def st(w,f=None):
    f=f or w.__dict__['_own']; c=f.people.find('the captain') or f.people.captain; b=f.dealings.boat
    print('     captain',c.name,'hull',c.hull,'where',c.where,'aboard',c.aboard,'| followed',w.own.id if w.own else None,'| boat away',b.away,'lost',b.lost,'hull',b.hull,'| gone',B.gone_down(f),'| dead',dead(w))
pat=('launch','gone down','boat','lost','hoist','aboard','ashore','ship is')
if M=='one':   # aboard as she founders, then into the launch
    w,h=make([(0,12),(30,20)],off_nm=.4); w.run(900); f=w.own; wt=f.water; sink(f); t=w.clock.tick; w.run(120); st(w); q(w,'go to the boat'); w.run(60); st(w); q(w,'come aboard','go below','come alongside','pull for the ship','the boat alongside','hoist in the boat','return aboard','the ship','set the topsails'); w.run(1500); st(w); show(f,t,pat); q(w,'where am I','come alongside the Harpy'); w.run(900); st(w); q(w,'come aboard','go to the boat','where am I'); w.run(900); st(w)
if M=='ashore':
    w=at_anchor_in(CARRICK_ROAD,ship=FRIGATE); f=w.own; q(w,'go ashore'); w.run(2400); st(w); sink(f); t=w.clock.tick; w.run(60); st(w); q(w,'where am I','return aboard','the boat','send for the boat','go aboard'); w.run(3600); st(w); show(f,t,pat); q(w,'where am I','the boat','the time','the people','go to the boat','walk to the quay','return aboard','the ship','hire a boat','go to the inn','write a letter to the Admiralty: she is lost','the town','send the boat ashore','demand a boat of the yard'); w.run(1800); st(w)
if M=='errand':  # the errand's boat away ashore with someone; to another ship, with a person, and fetching one; sink while out, alongside and coming back
    for when in (300,900,1300,1700):
        w,h=make([(0,12),(30,20)],off_nm=.5); w.run(900); f=w.own; o=f.people.find('the surgeon').name; w.submit(f'send the boat to the Harpy with {o}'); w.run(when); sink(f); t=w.clock.tick; w.run(3600); print('## sunk',when,'s after'); show(f,t,pat,220); p=f.people.find(o) or next(x for x in w.registry.persons() if x.name==o); print('    ',o,p.hull,p.where,p.aboard); st(w)
    w=at_anchor_in(CARRICK_ROAD,ship=FRIGATE); f=w.own; q(w,'send the boat ashore for water'); w.run(900); sink(f); t=w.clock.tick; w.run(5400); print('## ashore for water'); show(f,t,pat,220); st(w)
if M=='visit':  # he is aboard the Harpy, her boat brings him home as his ship sinks; and the Harpy sinks with him aboard her; and her boat out
    w,h=make([(0,12),(30,20)],off_nm=.3); w.run(900); f=w.own; w.submit('go to the boat'); w.run(60); w.submit('come alongside the Harpy'); w.run(600); st(w); q(w,'come aboard'); w.run(200); sink(f); t=w.clock.tick; w.run(2400); print('## his own ship sinks while the Harpy s boat brings him'); show(f,t,pat); show(h,t,pat); st(w)
    w,h=make([(0,12),(30,20)],off_nm=.3); w.run(900); f=w.own; w.submit('go to the boat'); w.run(60); w.submit('come alongside the Harpy'); w.run(600); sink(h); t=w.clock.tick; w.run(120); print('## the Harpy sinks with him aboard'); st(w); q(w,'where am I','go to the boat','come aboard','the boat'); w.run(1800); show(h,t,pat); show(f,t,pat); st(w); q(w,'where am I','set the topsails','go to the boat','come aboard'); w.run(1200); st(w)
if M=='consort': # a boat of ours sent to the Harpy that has sunk; a boat of the Harpy s out as she sinks; her captain in her launch
    w,h=make([(0,12),(30,20)],off_nm=.4); w.run(900); f=w.own; o=f.people.find('the surgeon').name; w.submit(f'send the boat to the Harpy with {o}'); w.run(200); sink(h); t=w.clock.tick; w.run(3600); print('## the Harpy sunk as our boat pulls for her'); show(f,t,pat,230); show(h,t,pat,230); p=f.people.find(o); print('    ',o,p.hull,p.where); q(w,f'send the boat to the Harpy with {o}','come alongside the Harpy','go aboard the Harpy')
    w,h=make([(0,12),(30,20)],off_nm=.4); w.run(900); f=w.own
    with w.as_hull(h): print(h.submit('go to the boat').text[:100])
    w.run(60); sink(h); w.run(120); bb=[x for x in w.hulls.values() if getattr(x,'boat_of',None)]; print([x.id for x in bb]); t=w.clock.tick
    for x in bb:
        with w.as_hull(x): [print('   >',k,x.submit(k).text[:200]) for k in ('come aboard','come alongside','come alongside the Amazon')]
    w.run(900); show(f,t,pat); print([ (p.name,p.hull,p.where) for p in w.registry.persons() if 'Pope' in p.name][:2])
