from lib import *
from freesail.api import sail_keys as K
# the keys a door is given: each her own, by every wording of the order, with two alike and two apart
for title,s in(('two alike',[('alder','merchant brig','britain',30,1.0),('birch','merchant brig','britain',30,1.05)]),('apart by distance',[('alder','merchant brig','britain',30,1.0),('birch','merchant brig','britain',30,2.0)]),('apart by a point',[('alder','merchant brig','britain',24,1.0),('birch','merchant brig','britain',38,1.5)]),('enemy, friend',[('alder','frigate','france',33,0.4),('birch','frigate','britain',30,0.5)])):
    w=scene(s); print('##',title); ks={v:K.key_of(w,v) for v in('alder','birch')}; print('   keys',ks, 'differ',ks['alder']!=ks['birch'])
    for v in('alder','birch'):
        for form in('chase {}','make out {}','the glass on {}','take a bearing of {}'):
            line,guess=K.door_order(w,form.format(ks[v]))
            if guess: print('   ',v,form,'-> refused:',guess[:110]); continue
            e=w.submit(line); d=str(e.data); t=[x for x in('alder','birch') if f"'{x}'" in d or f'sail:{x}' in d]; print('   ',v,form,'->',t,'WRONG <<<' if t!=[v] else 'hers')
