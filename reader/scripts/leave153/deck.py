from lib import *
from lib import _officer_seated
def go(title,seat,*orders):
    print('##',title); w=world_at(); h=_officer_seated(w) if seat else None; w.run(5)
    for o in orders:
        if callable(o): o(w,h); continue
        actor=None
        if isinstance(o,tuple): actor,o=o
        e=w.submit(o,actor=actor) if actor else w.submit(o); w.run(3)
        dv=[x.text for x in w.log if x.kind=='ship.command_devolved' and x.tick>=w.clock.tick-4]
        print(f"   {'officer: ' if actor else ''}{o[:60]:60s} -> {e.text[:170]}{'  || '+dv[-1] if dv else ''}   [officer has deck: {h.agent.deck if h else '-'}]")
    return w,h
go('cabin and back',1,'go below',(HIS,'set the royals'),(HIS,'tack ship'),'come on deck',(HIS,'set the royals'),'I have the deck',(HIS,'set the royals'),'go below')
go('gunroom, sick berth, cockpit, hold',1,'go to the gunroom','come on deck','I have the deck','go to the sick berth','come on deck','I have the deck','go to the hold','come on deck')
go('from cabin on to the sick berth, the deck taken back while below',1,'go below','I have the deck','go to the sick berth','come on deck')
go('to the top, and to the cabin from aloft',1,'go aloft','come on deck')
go('officer has the deck already',1,'you have the deck','go below','come on deck')
def sick(w,h): w.stations.holder(OFFICER).sick=True; print('   (the officer falls sick)')
def asleep(w,h): h.agent.paused=True; print('   (the station paused)')
go('officer sick',1,sick,'go below')
def paused(w,h):
    try: print('   pause:',h.pause() if hasattr(h,'pause') else 'n/a')
    except Exception as e: print('   pause',type(e).__name__,e)
go('officer paused',1,paused,'go below')
go('nobody seated',0,'go below','come on deck','go to the sick berth','come on deck','go to the gunroom')
def stand(w,h): h.stand_down('done') if hasattr(h,'stand_down') else None
