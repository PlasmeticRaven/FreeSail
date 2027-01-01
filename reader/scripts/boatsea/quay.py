import sys; M0=sys.argv[1]; sys.argv=['x','none']
exec(open(__import__('os').environ['S']+'/bt/second.py').read().split("w,fly,me,e=")[0].replace("M0=sys.argv[1]","M0='x'"))
if M0=='x': pass
w=at_anchor_in(CARRICK_ROAD,ship=FRIGATE); f=w.own; from freesail.world import knowledge; me=knowledge.players_person(w)
q(w,'go to the boat'); w.run(60); sink(f); w.run(60); q(w,'pull for the quay'); 
for k in range(60):
    w.run(60)
    if me.where!='deck' and not str(me.hull or '').endswith('launch'): break
print('after',k+1,'min'); s2(w,me); q(w,'where am I','land','go ashore','step ashore'); w.run(900); s2(w,me); q(w,'where am I','go to the market','hire a waterman','go to the tavern'); w.run(1200); s2(w,me); show(f,300,('launch','quay','ashore','gone')); [show(x,300,('launch','quay','ashore','gone')) for x in w.hulls.values() if x is not f]
