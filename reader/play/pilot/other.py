"""When he will not take her, or the captain takes her back: night, fog, a channel without water, the conn taken back in the channel. other.py K CASE"""
import sys; K,case=sys.argv[1:3]; src=open(K+'/round.py').read().split("if __name__=='__main__':")[0].replace("at='1805-06-15T00:00'","at='1805-06-14T09:12'").replace("at='1805-06-15T02:00'","at='1805-06-14T09:15'")
if case=='fog': src=src.replace("d['ports']=[port]","d['ports']=[port]; d['weather']['sky']=dict(sky='thick',weather='fog',visibility='a cable')")
exec(src)
def anchored(p,i,o,h='08'):
    w=world(p,i,o,'',start=f'1805-06-14T{h}:00'); come_in(w,p); 
    if w.dealings.pilot is not None and not w.at_anchor: say(w,'come to an anchor')
    until(w,lambda w:w.at_anchor or aground(w),.7); w.run(1200); show(w); return w
if case=='back':
    for o in ('heave to','I have the conn','steer south','come to an anchor'):
        w=anchored('falmouth',225,315); print('#####',o); say(w,'let the pilot take her out'); w.run(35*60); show(w); where(w,'IN THE CHANNEL'); say(w,o); w.run(600); show(w); where(w,'ten minutes on'); read(w,'the pilot'); n=len(list(w.log)); 
        if o=='I have the conn': say(w,'steer S by E'); w.run(900); show(w); where(w); say(w,'let the pilot take her out'); w.run(900); show(w); where(w,'given again')
elif case=='night':
    w=anchored('falmouth',225,315,'17'); print('#####'); w.run(0); until(w,lambda w:w.clock.ship_time.hour>=21 or w.dealings.pilot is None,5,every=0); where(w); say(w,'let the pilot take her out'); w.run(3600); show(w); where(w)
elif case=='fog':
    w=anchored('falmouth',225,315); print('#####'); read(w,'the pilot'); say(w,'let the pilot take her out'); w.run(3600); show(w); where(w)
elif case=='morlaix':
    FROM['morlaix']=('48 45.5 N 3 56 W',170); NAT['morlaix']='france'; w=anchored('morlaix',300,180); print('#####'); read(w,'the port'); say(w,'let the pilot take her out'); w.run(7200); show(w); where(w)
