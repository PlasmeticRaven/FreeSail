"""The pin of test_truth_7_1137: where the tow lies by the second; with any word after, the long-boat manned for the tow on a tree that mans the jolly boat, and nothing else changed. From a worktree top: pin-tow.py [x]"""
import sys; sys.path.insert(0,'.')
import tests.test_boat_command as T; from freesail.world import boats as B
if len(sys.argv)>1:  # the tree before, with her long-boat manned for the tow and nothing else
    old=B.tow_with_boat; man=B.man_boat
    B.man_boat=lambda w,s,words='',by='',**k: man(w,s,'long-boat' if by=='for the tow' else words,by=by,**k)
w=T.hove_to_world(); w.world_order(T.H.CREWED); w.run(125)
for x in ('ship "Nancy": order heave to for a watch',T.TOW): w.world_order(x)
w.run(300)
for k in (0,1,60,120,214):
    w.run(k); v=w.vessels.find('Nancy'); b=T.boat_of(w,v); n=v.crew; 
    if b is None: print(w.clock.tick,'no boat',n.position); continue
    d=n.position.offset_to(b.position); print(w.clock.tick,b.ship.name,'ship',(round(n.position.lat_deg,8),round(n.position.lon_deg,8)),'boat from ship m',tuple(round(x,2) for x in d),round((d[0]**2+d[1]**2)**.5,2),'pull N',round(n.ship.extra['tow']['force_n']),'way',round(n.ship.dyn.u,4))
w.run(825-w.clock.tick); v=w.vessels.find('Nancy'); b=T.boat_of(w,v); print('AT THE PIN',b.position.lat_deg,b.position.lon_deg)
