"""A yes to one thing and a no to another; a yes, and what is done with it; words that a captain says. after.py K"""
import sys; exec(open(sys.argv[1]+'/scene.py').read())
def start(): w,h=sea(start='1805-06-12T19:00'); w.submit('set plain sail'); w.run(900); h.agent.notices.clear(); w.__dict__['_n']=len(list(w.log)); return w,h
def scene(tag,*lines):
    print('\n==',tag); w,h=start()
    for x in lines:
        if isinstance(x,int): go(w,h,x)
        elif x.startswith('O:'): (off if x[2:].startswith(('say','ask')) else order)(w,h,x[2:])
        else: cap(w,h,x)
    notices(h)
scene('yes to tacking, no to the royals','O:say to the captain May I tack ship, sir?','tell the officer yes','O:say to the captain May I take in the royals, sir?','tell the officer no','O:tack ship')
scene('no to the royals, yes to tacking','O:say to the captain May I take in the royals, sir?','tell the officer no','O:say to the captain May I tack ship, sir?','tell the officer yes','O:take in the royals','O:tack ship')
scene('leave by name, then no to another thing','you may tack ship','O:say to the captain May I take in the royals, sir?','tell the officer no','O:tack ship')
scene('two yeses','O:say to the captain May I take in the royals, sir?','tell the officer yes','O:say to the captain May I heave the lead, sir?','tell the officer yes','O:take in the royals','O:heave the lead','O:take in the royals')
scene('once only','O:say to the captain May I tack ship, sir?','tell Mr Pearce make it so','O:tack ship',900,'O:tack ship')
scene('the captain says','O:say to the captain May I tack ship, sir?','aye','yes','very well, Mr Pearce','say to Mr Pearce aye','say to the officer of the watch yes, tack her','answer Mr Pearce yes','Mr Pearce, tack ship','tell Mr Pearce to carry on','O:tack ship')
scene('general by tell','Mr Pearce, you have the deck','tell Mr Pearce you may work the ship','O:tack ship','you may work the ship','O:tack ship')
scene('a yes six minutes after','O:say to the captain May I tack ship, sir?',360,'tell the officer yes','O:tack ship')
scene('a question of fact','O:say to the captain Is it too dark to tack ship, sir?','tell the officer yes','O:tack ship')
scene('asked by ask','O:ask the captain may I tack ship?','tell the officer yes','O:tack ship')
