# everything a player might say from the quay and from the boat, as her own captain
import os,sys; src=open(os.environ['S']+'/h/v.py').read(); src=src[:src.index("DOOR=[")]; mode=sys.argv[1]; exec(src)
SAY='''weigh|make sail|set the royals|take in the royals|come to an anchor|veer cable|heave to|wear ship|steer north|beat to quarters|secure from quarters|run out the guns|heave the lead|heave the log|make her out|ask the lookout|ask the officer how she lies|ask the officer of the watch: what do you see|tell the officer of the watch to weigh|tell the officer of the watch: weigh at once|officer, weigh|Mr Pearce, weigh|officer of the watch: you may weigh|you may weigh|you may weigh, Mr Pearce|you may heave to|you may not weigh|you may work the ship|you may tack or wear as you think fit|you have the deck|I have the deck|I have her|hand over the deck|take the deck, Mr Pearce|call me at eight bells|call me if the wind shifts|carry on|captain: carry on|standing order "w": every glass then weigh|belay standing order "w"|resume standing order "w"|strike standing order "w"|belay all standing orders|standing orders|read the standing orders|draft a book "n": standing order "z": every glass then weigh|post the book "n"|post the sheet "n"|the book|make the signal to weigh|make the signal: proceed to Plymouth|hoist our colours|haul down our colours|show the private signal|answer the signal|hail the Lynx: what ship is that?|hail the frigate|hail the Amazon: weigh|say to her: weigh|say good day, sir|speak the Lynx|shout to the ship|call out to the Amazon: weigh|tell the master to weigh|send for the master|send for the officer|tell the boatswain: rig the boat|tell the carpenter: sound the well|sound the well|pump ship|splice the main brace|short allowance|full allowance|allowance|muster|muster the hands|exercise the great guns|fire a gun|hoist in the boat|cut the boat adrift|send the boat ashore|recall the boat|send the boat to the Lynx|come aboard|sleep|turn in|eat|drink|take a drink|how am i|where am i|who has the deck|the report|the reckoning|read the log|the strangers|the glass|the wind|the time|the purse|buy provisions|write in the log: all well|write in the journal: all well|take a sight|set the reckoning to 50 9 N 5 4 W|wake me at dawn|stand by until eight bells|every glass then weigh|at eight bells weigh|when the wind shifts then weigh|go below|go to the cabin|go aloft|come on deck'''.split('|')
def ask(w,xs):
    a=w.first_hull
    for x in xs:
        n=len(a.log); k,t=typed(w,x); w.run(3); new=[e for e in list(a.log)[n:] if e.kind not in('order.rejected','query') and not e.kind.startswith(('agent.res','agent.stood'))]
        no=k in('order.rejected','EXC') ; print(('refused ' if no else 'TAKEN   ')+repr(x)+' -> '+k+': '+' '.join(t.split())[:260 if not no else 330])
        for e in new[:3]:
            if not no: print('             log',e.kind,e.text[:120])
def home(w): 
    for _ in range(90):
        w.run(60); me=caps(w)['Amazon']
        if me.hull and nm(w,me.hull)=='Amazon' and me.where!='boat': return True
w,l=start(); a=w.first_hull
off=model(a,OFF) if 'model' in sys.argv else None
if mode=='quay':
    P(w,'go ashore'); w.run(3600); wh(w); ask(w,SAY)
if mode=='boat':
    P(w,'go ashore'); 
    for _ in range(120):
        w.run(30)
        me=caps(w)['Amazon']
        if me.where=='boat' and me.hull is None and not M._in_the_boat_at_the_side(w,me): break
    w.run(20); wh(w); print('at the side',M._in_the_boat_at_the_side(w,caps(w)['Amazon']),clock(w) if 'clock' in globals() else w.clock.tick) 
    ck=tempfile.mktemp(suffix='.ckpt'); from pathlib import Path; replay.write_checkpoint(w,Path(ck))
    for i in range(0,len(SAY),25):
        w=replay.read_checkpoint(Path(ck))[1]; print('  -- fresh from the boat'); ask(w,SAY[i:i+25]); 
if mode=='side':
    P(w,'go ashore'); w.run(3); wh(w); ask(w,SAY[:60])
