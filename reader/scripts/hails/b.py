from lib import *
import re
TWO=('ship: a merchant brig "Anna" of Britain at 49 45 N 5 30 W, bound for Falmouth','ship: a cutter "Bess" of Britain at 49 45.1 N 5 30 W, bound for Falmouth','ship "Anna": intent bound for Falmouth','ship "Bess": intent bound for Falmouth','ship "Anna": order heave to for a watch','ship "Bess": order heave to for a watch')
ck=make("crewed",TWO)
def allshown(dh):
    out=[]
    for t in data(dh):
        s=' '.join([str(t.get('word') or '')]+[str(x) for x in (t.get('heard') or [])])
        out.append((t['tick'],re.findall(r'word number (\d+)',s)))
    return out
def sixteen(who,gap,ups,label):
    w=load(ck); dh=director(w,"a watch"); hull=K.station_world(w,"Anna")[1]
    wakes=[]
    for n in range(1,17):
        at=w.clock.tick
        if who=='anna': e=hull.submit(f"hail the Bess: word number {n}, what news?",actor="the captain")
        else: e=w.submit(f"hail the brig: word number {n}, what news?")
        if 'hail' not in e.kind: print('  ??',e.kind,e.text[:120])
        w.run(3); wk=woke(dh,at)
        if wk: wakes.append((n,clock(w)))
        if not dh.agent.standing_by: again(w,dh,ups)
        w.run(gap)
    again(w,dh,ups,"how goes it?")
    sh=allshown(dh); flat=[x for _,l in sh for x in l]
    print(label,'\n  wakes at hails',wakes,'\n  shown per turn',[l for _,l in sh if l],'\n  every one once, in order:',flat==[str(i) for i in range(1,17)],'| standing at end',dh.agent.standing_by)
    last=[t for t in data(dh) if t.get('heard')]
    if last: print('  a heard list, 2 first:',last[-1]['heard'][:2])
sixteen('anna',55,"a watch","16 by the Anna's captain to the Bess, a minute apart, director on a watch")
sixteen('anna',5,"a watch","16 by the Anna's captain, 10 s apart")
sixteen('anna',55,"a hail","16 by the Anna's captain, a minute apart, re-standing by for a hail")
sixteen('player',55,"a watch","16 by the player to the Nancy, a minute apart, director on a watch")
