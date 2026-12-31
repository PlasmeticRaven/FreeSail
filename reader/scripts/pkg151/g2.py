from lib import *
print('=== G2 her captain visiting us gives away what our captain keeps')
w,v,h=two_frigates(); us=w.players; cap=h.people.captain; from freesail.orders import free as F
hs=h.people.find('the surgeon'); hl=h.people.find('the first lieutenant')
goes(w,'Lynx',cap.name,'the frigate'); print('   aboard us',wait(w,lambda: cap.hull==us.id,80))
mine=[t for t in TH.things_of(w) if t.is_letter and t.keeper_home==str(us.id)][0]; hers=[t for t in TH.things_of(w) if t.is_letter and t.keeper_home==str(h.id)][0]
with w.as_hull(us):
    print('   why he may not reach ours:',TH.reach_why(w,cap,mine)); print('   why he may not reach his own:',TH.reach_why(w,cap,hers)); print('   why we may not reach his:',TH.reach_why(w,w.people.captain,hers))
