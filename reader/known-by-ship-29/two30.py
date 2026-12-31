# games of two crewed hulls, one cause at a time: two30.py SCENE OUT.json  (run from the root of a tree). The end of a ship is put in at its tick in play and in the replay alike.
import sys,os,json,gzip,hashlib; sys.path.insert(0,os.getcwd())
from pathlib import Path
import freesail.api.sail_keys as K, freesail.core.world as CW
class _S: token_hex=staticmethod(lambda n:'ab'*n)
K.secrets=_S; CW.rules_fingerprint=lambda *a:'the same'
from freesail.core import replay; from freesail.core.world import World
from freesail.api.session import ship_factory
from freesail.world import things as TH
from freesail.world.water import WaterState
from tests import test_known_by_their_ship as T
from tests import test_boat_command as B
scene,out=sys.argv[1],Path(sys.argv[2]); ENDS={}
whole=World._second
def second(self):
    whole(self)
    if self.is_followed and self.clock.tick in ENDS:
        name,how=ENDS[self.clock.tick]; v=self.vessels.find(name)
        if v is not None and not v.done:
            if how=='founders' and v.crew is not None:
                with self.as_hull(v.crew): v.crew.water._founder(WaterState(),self.clock.tick)
            else: v.put_out()
World._second=second
R=[]
def say(k,v): R.append([k,v])
def folk(w): return sorted([p.name,p.id,str(p.home),str(p.hull)] for p in w.registry.persons() if not str(p.id).startswith('s0'))
def things(w): return [[t.name,t.keeper,t.keeper_home,t.place,str(t.hull)] for t in w.registry.things]
def ends(w,name,how,after=20): ENDS[w.clock.tick+after]=(name,how)
def order(w,hull,*o):
    for x in o:
        with w.as_hull(hull): e=w.submit(x)
        say('order '+str(hull.ship.name)+': '+x,e.kind+' | '+e.text)
        w.run(5)
LET='a letter from the admiral to the captain, sealed: "{}", in the keeping of {}'
def two():
    w=T.hove_to_world(); T.D.set_brief(w,'quiet-passage',source='the test')
    for x in(T.LYNX,'ship "Lynx": order heave to for a watch'): assert w.world_order(x).data.get('result')=='done',x
    w.run(125); v,h=T.K.station_world(w,'Lynx')
    for deck,x,n in((w.players,'aboard: a letter for Rochefort, on the cabin table, sealed: "Rochefort."','the letter for Rochefort'),(h,'aboard the Lynx: a letter for Ushant, on the cabin table, sealed: "Ushant."','the letter for Ushant')):
        e=w.world_order(x); assert e.data.get('result')=='done',e.text
        order(w,deck,'go to the cabin','take '+n,'come on deck')
    return w,v,h
def moved():
    from tests import test_company_moved as M
    return M
def prize():
    from tests import test_prizes as Z
    w,b,h=Z._struck_brig(); who='Mr Ward'; e=w.world_order('aboard: a letter from the captain to the prize master, sealed: "Carry her to Falmouth.", in the keeping of '+who); assert e.data.get('result')=='done',e.text
    say('before',[things(w)]); order(w,w.players,'the people'); order(w,w.players,'take possession of her'); w.run(60); say('master',[[p.name,p.id,p.home,str(p.hull)] for p in w.registry.persons() if p.name==who]); return w,b,h
if scene.startswith('prize'): w,v,hull=prize()
elif scene.startswith('letters') or scene in('read','fetch','fetchname','sayas'): w,v,hull=two()
else: w,hull,mate=T._mate_aboard_us()
say('begun',[w.clock.tick,things(w),folk(w)])
if scene=='letters-end': ends(w,'Lynx','out')
if scene=='letters-founder': ends(w,'Lynx','founders')
if scene=='mate-founder': ends(w,'Nancy','founders')
if scene=='mate-end': ends(w,'Nancy','out')
if scene=='read':
    order(w,w.players,'read the letter','the people','give the letter to the first lieutenant','the people'); order(w,hull,'read the letter','the people','give the letter to the first lieutenant','the people','read the first letter')
if scene.startswith('fetch'):
    hers=hull.people.find('the surgeon'); say('sent',w.world_order(f'ship "Lynx": order send the boat to the frigate with {hers.name}').text)
    for _ in range(200):
        w.run(30)
        if hers.hull==w.players.id and not hull.dealings.boat.away: break
    say('back',w.world_order('ship "Lynx": order send the boat to the frigate for '+(hers.name if scene=='fetchname' else 'the surgeon')).text); w.run(1500)
if scene.startswith('prize'):
    order(w,hull,'the people','read the letter','where is the letter')
if scene=='prize-home':
    order(w,w.players,'recall the prize master','give the prize up','let the prize go'); w.run(900); order(w,w.players,'the people')
if scene=='prize-end': ends(w,'X','out')
if scene=='sayas':
    say('says',w.world_order(f'say as {hull.people.captain.name}: More than two hundred remain aboard.').text); say('and ours',w.world_order(f'say as {w.people.captain.name}: I am the player.').text)
p=out.with_suffix('.save.json'); replay.save_to_file(w,p); w0,r=replay.load_report(p,ship_factory); say('saved before',r.how)
w.run(400); w0.run(400); say('the loaded goes the same',[h.log.digest() for h in w.hulls.values()]==[h.log.digest() for h in w0.hulls.values()])
order(w,w.players,'the people','read the letter')
say('after',[w.clock.tick,things(w),folk(w),sorted(w.hulls),w.registry.__dict__.get('lost_ships')])
q=out.with_suffix('.end.json'); replay.save_to_file(w,q)
a,r=replay.load_report(q,ship_factory); say('by checkpoint',r.how)
g,s=replay.read_checkpoint(replay.checkpoint_path(q)); u=replay._Unpickler(__import__('io').BytesIO(replay.checkpoint_bytes(w))).game()[0]
c=replay.replay(json.loads(q.read_text()),ship_factory)
st=lambda x:[x.clock.tick,{str(k):h.log.digest()[:12] for k,h in x.hulls.items()},things(x),folk(x)]
say('checkpoint, game() and acts the same',[st(a)==st(w),st(u)==st(w),st(c)==st(w)])
for x in(w,a,c): x.run(1200)
say('and twenty minutes on',[st(a)==st(w),st(c)==st(w)]); say('end',st(w))
z=out.with_suffix('.last.json'); replay.save_to_file(a,z); say('again',[replay.load_report(z,ship_factory)[1].how])
L={str(k):[[e.tick,e.kind,e.text] for e in h.log] for k,h in w.hulls.items()}
json.dump(dict(R=R,L=L),open(out,'w'))
for k,v in R: print(k,'|',str(v)[:700])
