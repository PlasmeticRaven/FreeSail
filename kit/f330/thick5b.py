import sys,os,json; root,tag=sys.argv[1:3]; sys.path[:0]=[root,root+"/tests"]; os.chdir(root)
import tests.test_known_truths as m
w,_=m.the_passage(m.GATE_5B_PASSAGE_THICK,m.GATE_5B_THICK_HOURS); l=w.log; p=w.position; d=w.ship.dyn
json.dump({"digest":l.digest(),"end":[repr(p.lat_deg),repr(p.lon_deg)],"lines":[[e.tick,e.kind,e.text,repr(e.data)] for e in l]},open(f"/tmp/claude-0/s/090418368502/scratchpad/p147/f330/t5b-{tag}.json","w")); print(tag,l.digest()[:16],len(l))
