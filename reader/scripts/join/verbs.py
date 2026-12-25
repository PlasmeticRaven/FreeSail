# every verb of the vocabulary, bare and with a likely object, from the boat under way and from the quay; what is DONE
import os,sys; src=open(os.environ['S']+'/h/v.py').read(); src=src[:src.index("DOOR=[")]; mode=sys.argv[1]; exec(src)
from pathlib import Path
from freesail.orders import vocabulary as V
voc=V.load_vocabulary(); vs=voc.verbs; vs=vs if isinstance(vs,dict) else {v.verb:v for v in vs}
OBJ={'sail':['the royals'],'anchor':['','the best bower'],'stores':['ten tons of water','twenty tons of coal'],'cargo':['1 ton of tin'],'boat':[''],'hands':['ten men']}
w,l=start()
P(w,'go ashore')
for _ in range(200):
    w.run(30); me=caps(w)['Amazon']
    if mode=='boat' and me.where=='boat' and me.hull is None and not M._in_the_boat_at_the_side(w,me): break
    if mode=='quay' and me.where=='shore': break
w.run(20); wh(w); w.first_hull.purse.pounds=100.0
ck=Path(tempfile.mktemp(suffix='.ckpt')); replay.write_checkpoint(w,ck)
lines=[]
for k,v in vs.items():
    o=getattr(v,'object','') or ''; ex=list(getattr(v,'examples',()) or ()); 
    lines+= [(k,o,x) for x in dict.fromkeys(ex+[k]+[f'{k} {q}'.strip() for q in OBJ.get(o,[])])]
extra=['take in ten tons of water','take in twenty tons of coal','buy provisions for ten days','enter ten men','press ten men','discharge the sick','hire a pilot','take a pilot','take the pilot','pay the hands','make good the stores','jettison ten tons of water','pump out ten tons of water','start the water','heave the guns overboard','clear for action','double the lookouts','send a man aloft','caulk the seams','fother the leak','secure the pumps','man the pumps','rig the pumps','repair the rigging','flog a man','give the men grog','raise the allowance','shift our berth','unmoor','slip the cable','set the watch','call all hands','name the prize','set the clocks','observe the sun','work up the reckoning','lay off a course to Plymouth','shape a course for Plymouth','bound for Plymouth','captain: bound for Plymouth']
lines+=[('extra','',x) for x in extra]
print(len(vs),'verbs',len(lines),'lines')
for i,(k,o,x) in enumerate(lines):
    if i%12==0: w=replay.read_checkpoint(ck)[1]
    n=len(w.first_hull.log); kd,t=typed(w,x); w.run(2)
    if kd not in('order.rejected','EXC') and not kd.startswith('query'): print('DONE',f'[{k}|{o}]',repr(x),'->',kd,' '.join(t.split())[:170])
