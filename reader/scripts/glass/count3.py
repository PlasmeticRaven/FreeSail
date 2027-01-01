"""Each place its own fresh look (he looks once a minute), then real time passes: the enemy closes
at eight knots, the friend keeps her place from us. The order is read by the game's own search
(sails.named, nothing done); one in ten is then given in earnest and compared."""
from lib import *
import random,collections
from freesail.world.geo import destination
from freesail.orders import sails
from freesail.ship.stub import OrderError
R=random.Random(23); C=collections.defaultdict(collections.Counter); looks=set(); agree=collections.Counter()
AGES=(0,60,120,180,300); N=300
def find(w,o):
    try: return sails.named(w.ship,o) or []
    except OrderError as e: return ['ASKED'] if 'sail answer to' in str(e) else []
def board(w,line):
    # as orders/fight.py does it, the helm not touched
    look=w.lookout
    if hasattr(look,'which_of'):
        if look.which_of(line,w): return ['ASKED']
        if not look.ours_so_called(line,w): line=look.meant(line,w)
    return find(w,'give chase to '+line)
SECOND=sys.argv[1] if len(sys.argv)>1 else 'britain'
def new():
    w=scene([('enemy','frigate','france',40,0.6),('friend','frigate',SECOND if SECOND!='unknown' else 'britain',45,0.9)],settle=5)
    for o in('beat to quarters','clear for action'): w.submit(o)
    w.run(600)
    if SECOND=='unknown':
        from freesail.world.signals import vessel_locker
        c=vessel_locker(w.vessels.find('friend')).colours; c.nation=''; c.adjective=''
    return w
def put(w,o1,d1,o2,d2):
    h=math.degrees(w.ship.heading)
    w.vessels.find('enemy').position=destination(w.position,h+o1,d1*1852); w.vessels.find('friend').position=destination(w.position,h+o2,d2*1852)
for n in range(N):
    if n%50==0: w=new()
    o1=R.uniform(25,75); o2=o1+R.uniform(-14,14); d1,d2=R.uniform(.3,2.2),R.uniform(.3,2.2)
    # to just past his next look, each held in her place
    while True:
        put(w,o1,d1,o2,d2); w.run(1)
        if w.clock.tick%60==59: put(w,o1,d1,o2,d2); w.run(2); break
    put(w,o1,d1,o2,d2)
    its={i['id']:i for i in w.readings['strangers']['items']}
    if not {'enemy','friend'}<=set(its): C['not both seen']['n']+=1; continue
    line=its['enemy']['words'].split(':')[0]; fl=its['friend']['words'].split(':')[0]; looks.add((line,fl))
    kind='alike' if fl==line else 'apart'; t=0
    for age in AGES:
        while t<age:
            t+=10; d=max(.1,d1-8*t/3600); put(w,o1,d,o2,d2); w.run(10)
        m=board(w,line); C[('board',kind,age)][m[0] if m else 'refused']+=1
        for verb,form in(('engage','engage {} to starboard'),('chase','give chase to {}')):
            m=find(w,form.format(line))
            C[(verb,kind,age)][m[0] if m else 'refused']+=1
    if n%10==0:
        o='engage '+line+' to starboard'; m=find(w,o); d=str(w.submit(o).data)
        agree[(m==[x for x in('enemy','friend') if f"'{x}'" in d or f'sail:{x}' in d])]+=1; w=new()
print('places',N,'different pairs of lines',len(looks),'search and the order given agree',dict(agree))
for k in sorted(C,key=str): print('  ',k,dict(C[k]))
