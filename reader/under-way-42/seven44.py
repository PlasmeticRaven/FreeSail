import sys,os,json; S='SCRATCH'; t=sys.argv[1]; os.chdir(f'{S}/{t}'); sys.path.insert(0,os.getcwd())
import inspect,tests.test_known_truths as T
print(inspect.getsource(T.test_truth_7_621_the_officer_does_not_send_the_same_thing_down_twice_within_a_glass) if hasattr(T,'test_truth_7_621_the_officer_does_not_send_the_same_thing_down_twice_within_a_glass') else '')
w=T._harbour_game("data/scenarios/dispatches-falmouth.yaml"); T._said(w,"go below"); c=w.clock.tick
for k in range(30):
    w.run(600); h={}
    for e in w.log:
        if e.kind=="lookout.sighting" and str(e.data.get("id","")).startswith("sail:"): h[e.tick]=h.get(e.tick,0)+1
    print(t,w.clock.tick,len(h),'minutes of hails,',sum(h.values()),'sails',sorted(h)[-1:],w.position.lat_deg.__round__(3),w.position.lon_deg.__round__(3),flush=True)
json.dump([[e.tick,e.kind,str(e.actor),e.text] for e in w.log],open(f'{S}/out44/{t}-seven.json','w'))
