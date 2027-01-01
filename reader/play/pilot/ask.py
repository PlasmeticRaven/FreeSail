"""Anchored under the pilot, he leaves. What gets a player a pilot to go out? Every form I could think of."""
import sys; exec(open(sys.argv[1]+'/round.py').read().split("if __name__=='__main__':")[0])
w=world('falmouth',225,315,''); come_in(w,'falmouth'); 
if not w.at_anchor: say(w,'come to an anchor'); until(w,lambda w:w.at_anchor,.5)
w.run(900); show(w); read(w,'the pilot'); say(w,'keep the pilot'); say(w,'tell the pilot to stay aboard'); until(w,lambda w:w.dealings.pilot is None,2); print('---- pilot gone'); w.run(3600*3); show(w)
for x in ('let the pilot take her out','hail the pilot','call for a pilot','make the signal for a pilot','send for a pilot','send for the pilot','send the boat ashore for a pilot','send the boat ashore for the pilot','fire a gun for a pilot','take the pilot','the port','help pilot'): say(w,x); w.run(60)
print('---- ashore'); say(w,'send the boat ashore with the captain'); 
e=say(w,'go ashore'); until(w,lambda w:False,1); read(w,'the places'); say(w,"go to the pilots' office"); until(w,lambda w:False,.5); read(w,'look around'); say(w,'ask for a pilot'); say(w,'hire a pilot'); say(w,'engage a pilot to take her out'); read(w,'what news'); say(w,'go back to the ship'); until(w,lambda w:False,1.5); read(w,'the pilot')
print('---- get under way'); say(w,'get under way'); until(w,lambda w:any(e.kind=='port.pilot_hail' and w.clock.tick-e.tick<70 for e in w.log),2); where(w); say(w,'hail the pilot'); say(w,'take the pilot'); until(w,lambda w:w.dealings.pilot is not None,2); where(w); say(w,'let the pilot take her out'); until(w,lambda w:any(x.kind=='port.pilot_conn' and 'she is out by' in x.text for x in w.log) or aground(w),5); where(w,'END')
