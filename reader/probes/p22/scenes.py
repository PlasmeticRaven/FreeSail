# the mark against its officer, scene by scene; each game saved while work waits, and at its end, then loaded by three roads and held to the play, digest and all.  scenes.py DIR SCENE...
import sys,json,pathlib; sys.path.insert(0,'.')
from freesail.api.session import make_world,ship_factory
from freesail.agents import tools
from freesail.agents.fake import Fake,call,reply
from freesail.agents.model import Reply
from freesail.core import replay
from tests.test_knowledge import _officer_seated
D=pathlib.Path(sys.argv[1]); D.mkdir(exist_ok=True,parents=True); NEW='hands' ; stand=lambda: Fake([reply('',call('stand_by',until='eight bells'))],loop=True)
def O(*t): return [call('submit_order',text=x) for x in t]
def marks(w): return [(i.evo.id,i.subject_id,i.params.get('asked_by')) for i in w.ship.extra['evolutions'].instances if i.params.get('asked_by')]
def show(w,t=300): return [(e.tick,e.kind.split('.')[1],e.text.split('] ')[-1][:64],(e.data or {}).get('told')) for e in w.log if e.tick>=t and (e.kind=='evolution.manned' or (e.data or {}).get('told') or e.kind=='agent.resumed' and 'hands' in e.text)]
S1=lambda: Fake([reply('',call('stand_by',until='eight bells')),reply('',*O('set the mainsail','set the topgallants')),reply('',*O('brace the yards square','brace the yards sharp up')),reply('',call('stand_by',until='eight bells'))],when_done=reply('',call('stand_by',until='eight bells')))
for name in sys.argv[2:]:
    w=make_world(7,'data/ships/cutter.yaml'); w.run(300)
    st=reply('',call('stand_by',until='eight bells')); h=_officer_seated(w) if name=='second' else _officer_seated(w,[st,reply('',*O('set the mainsail','set the topgallants')),reply('',*O('brace the yards square','brace the yards sharp up')),st],loop=False); w.submit('you have the deck'); w.run(60); go=lambda n: w.run(n)
    if name=='back':       # stands down and the SAME model back at once
        h.door_act('stand_down','to rest','its own word'); h.reseat(stand(),identity=h.model_name,door='runner'); go(5)
    if name=='relief': h.door_act('stand_down','to rest','its own word'); h.reseat(stand(),identity='another',door='runner'); go(5)
    if name=='deck':       # hands the deck back and has it again
        print('   ',str(w.submit("I have the deck").text)[:90]); go(30); print('   ',str(w.submit('you have the deck').text)[:90]); go(5)
    if name=='cut': h.door_act('cut_off','no reply was to be had','the API door') if h.open_sample else print('    (no turn open)'); go(5)
    if name=='pause': print('   ',str(h.pause('to look at it'))[:90]); go(30); print('   ',str(h.resume())[:90]); go(5)
    if name=='second':     # the orders are a relief's, the second seating
        h.door_act('stand_down','to rest','its own word'); h.reseat(S1(),identity='another',door='runner'); w.submit('you have the deck'); go(60); h.agent.seatings
    print('##',name,'seating',h.agent.seatings,'released',h.agent.released,'marks',marks(w)); at=w.clock.tick; mid=json.loads(json.dumps(w.save())); replay.save_to_file(w,D/f'{name}.json'); go(1500); end=json.loads(json.dumps(w.save())); print('   play',show(w)); full=[(e.tick,e.kind,e.text,json.dumps(e.data,sort_keys=True,default=str)) for e in w.log]
    for how in ('checkpoint','transcript','acts','end transcript','end acts'):
        if how=='checkpoint': g,_=replay.load_report(D/f'{name}.json',ship_factory)
        else: g=replay.replay(end if how.startswith('end') else mid,ship_factory,road=replay.BY_ACTS if 'acts' in how else replay.BY_TRANSCRIPT)
        T=g.clock.tick; L=[(e.tick,e.kind,e.text,json.dumps(e.data,sort_keys=True,default=str)) for e in g.log]; same=L==[x for x in full if x[0]<=T][:len(L)]; m=marks(g)
        if not how.startswith('end'): g.run(1500)
        print('   %-14s'%how,'log same with data',same,'| marks',len(m),'| lines and wakes as in play',show(g)==show(w) if show(g)==show(w) else show(g))
        if not same: print('      ',[(a,b) for a,b in zip(L,full) if a!=b][:2])
