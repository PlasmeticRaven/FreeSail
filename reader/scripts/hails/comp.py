# who hails whom, on two trees: cruisers and strangers, neutrals, enemies, a prize, consorts; near us and far. prints the hail lines and a digest of every log
from lib import *
from tests.test_brains import world_at
from tests import test_brains as TB
import hashlib
def run(label,orders,mins=60,at=None,after=None,near=False):
    w=hove_to_world() if near else world_at(49.5,-5.5)
    if not near: w.submit('set plain sail'); w.submit('heave to')
    for x in orders:
        e=w.world_order(x)
        if e.data.get('result')!='done': print('   !!',x[:70],e.text[:160])
    if after: after(w)
    lines=[]
    w.run(mins*60)
    for e in w.log:
        if e.kind.startswith(('hail','sail.spoke','sail.within_hail','signal.private')) or 'She hails' in e.text or 'prize' in e.kind: lines.append(f'{str(e.ship_time)[11:16]} {e.kind}: {e.text[:200]}')
    dg=hashlib.sha1('\n'.join(f'{e.tick}{e.kind}{e.text}' for h in (w.hulls or {'':w}).values() for e in h.log).encode()).hexdigest()[:10]
    st=hashlib.sha1('\n'.join(str(s) for v in sorted(w.vessels.vessels,key=lambda v:v.name) for s in getattr(v,'story',())).encode()).hexdigest()[:10]
    print('==',label,'| logs',dg,'stories',st); [print('    ',l) for l in lines[:7]]
C=lambda name,nation,at,intent='cruise off the Lizard within 5 miles',what='brig-sloop':f'ship: a {what} "{name}" of {nation} at {at}, cruising off the Lizard, intent: {intent}'
M=lambda name,nation,at,what='merchant brig',to='Falmouth':f'ship: a {what} "{name}" of {nation} at {at}, bound for {to}, intent: bound for {to}'
def slow(n): return lambda w:setattr(w.vessels.find(n),'sailing_factor',0.1)
for nat in('Britain','the United States','Denmark','Spain','France'):
    run(f'a British cruiser and a merchant of {nat}, far from us',[M('Betsey',nat,'49 37 N 5 35 W'),C('Racoon','Britain','49 35 N 5 39 W','cruise off the Lizard within 20 miles')],after=slow('Betsey'))
run('a French cruiser and an American',[M('Betsey','the United States','49 37 N 5 35 W'),C('Renard','France','49 35 N 5 39 W','cruise off the Lizard within 20 miles')],after=slow('Betsey'))
for nat in('Britain','France','the United States'):
    run(f'a brig-sloop of {nat} within hail of us, under nobody',[C('Racoon',nat,'49 30.2 N 5 30 W')],10,near=True)
run('a consort under our orders within hail',[C('Active','Britain','49 30.2 N 5 30 W'),'ship "Active": under the orders of the ship'],10,near=True)
run('was a consort, put under nobody again',[C('Active','Britain','49 30.6 N 5 30 W'),'ship "Active": under the orders of the ship','ship "Active": under the orders of nobody','ship "Active": order bear up for the Amazon'],25,near=True)
run('two cruisers of no company',[C('Active','Britain','49 34.6 N 5 30 W'),C('Racoon','Britain','49 34.6 N 5 27.4 W')],60)
run('a merchant under our convoy and a strange cruiser',[M('Nancy','Britain','49 30.2 N 5 30 W'),'ship "Nancy": under the orders of the ship',C('Racoon','Britain','49 31 N 5 33 W','cruise off the Lizard within 20 miles')],90,near=True)
