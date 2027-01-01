"""Others in sight of a signal and its answer by night: a French privateer, an American brig, a British ship of no company of ours. What each is told, and does. strangers.py K"""
import sys; K_=sys.argv[1]; exec(open(K_+'/scene.py').read())
def other(name,nation,desc,miles,bears,intent): return dict(id=name.lower(),description=desc,name=name,nation=nation,miles=miles,bears=bears,goal='patrolling off the Lizard within 10 miles' if 'Lizard' in intent else intent,intent=intent,colours='shown')
for start in ('1805-06-12T23:00','1805-06-12T11:00'):
  for who in (other('Renard','france','cutter',2.2,45,'cruise for prizes off the Lizard within 10 miles'),other('Hope','united-states','merchant brig',2.2,45,'bound for Falmouth'),other('Lynx','britain','frigate',2.2,45,'keep the station off the Lizard within 10 miles')):
    print('\n==',start,who['name'],who['nation'])
    w=world([consort(1.8),who],start=start); m,o=w.vessels.find('Medusa'),w.vessels.find(who['name']); w.run(180); t=w.clock.tick
    print('  ',who['name'],f'{nm(w,o):.1f} miles from us,',f'{bearing_and_distance(m.position,o.position)[1]/1852:.1f} from the Medusa, {o.detail}'); say(w,'make the signal to tack'); w.run(900)
    for h,n in ((m,'Medusa'),(o,who['name'])):
        for e in crewlog(h):
            if e.tick>=t and (e.kind.startswith(('signal','captain.signal','lookout.light')) or ' light' in e.text.lower() and e.kind.startswith('lookout') or (e.kind=='order.accepted' and e.text.startswith('By the captain')) ): print('     ',n,e.tick,e.kind,e.text[:200])
        if not crewlog(h): print('     ',n,'(far)',story(h))
    for x in lines(w.log,t): print('      WE',x)
    print('   Renard etc puts down as answered:',[(k,getattr(x.get('hoist'),'book','')) for x in getattr(o.signals,'log',[]) for k in [x.get('kind')]])
