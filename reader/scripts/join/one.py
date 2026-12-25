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
lines=[('','',x) for x in ['the glass on','the glass on the frigate','put the glass on her','take a fix','work up the reckoning','allow no set','observe an azimuth','make her out','make out the frigate','sound the well','short allowance','heave the lead','heave the log','set the reckoning to 50 9 N 5 4 W','lay off a course to Plymouth','draft a book "n": standing order "z": every glass then weigh','muster','the well','the lead','how is her head','the damage','the stores','the company','the officers','read the log','the sails','the anchor','the cable','the lookout','the report','the state of the ship','the hold']]
print(len(vs),'verbs',len(lines),'lines')
for i,(k,o,x) in enumerate(lines):
    if True: w=replay.read_checkpoint(ck)[1]
    n=len(w.first_hull.log); kd,t=typed(w,x); w.run(2)
    if kd not in('order.rejected','EXC') or 1: print('DONE',f'[{k}|{o}]',repr(x),'->',kd,' '.join(t.split())[:170])
