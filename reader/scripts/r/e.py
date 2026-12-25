import os; src=open(os.environ['S']+'/r/c.py').read(); exec(src[:src.index("SC=dict(mcap")])
import json
def sails(w): 
    s=w.ship; return {n:str(getattr(x,'state',''))[:20] for n,x in (s.sails.items() if hasattr(s.sails,'items') else [(getattr(x,'name',i),x) for i,x in enumerate(s.sails)]) if 'jib' in str(n)}
def cmp(g,tag):
    print('   ##',tag); g.W('PLAY'); print('      jib',sails(g.w)); lines=[e.text[:80] for e in g.w.log]
    d=json.loads(json.dumps(g.w.save()))
    for road in(None,replay.BY_TRANSCRIPT,replay.BY_ACTS):
        try:
            if road is None: x=g.reload('checkpoint')
            else:
                x=G.__new__(G); x.w=replay.replay(d,ship_factory,road=road); x.d=Driver(x.w); x.seen=[]; x.n=len(x.w.log); print('   -- replay by',road)
            x.W(); print('      jib',sails(x.w),'log same',x.w.log.digest()==g.w.log.digest())
            if x.w.log.digest()!=g.w.log.digest():
                a=[e.text[:110] for e in g.w.log]; b=[e.text[:110] for e in x.w.log]; k=next((i for i,(p,q) in enumerate(zip(a,b)) if p!=q),min(len(a),len(b))); print('      first differs: play',a[k:k+1],'| replay',b[k:k+1])
        except Exception as e: print('   EXC',road,repr(e)[:300])
def r1():
    g=at_sea(ship,20); g.run(3*3600,show='xx'); g.T('sleep'); g.run(900,show='xx'); g.T('set the jib'); g.run(300,show='xx'); cmp(g,'slept, an order refused from the cabin'); g.T('come on deck'); g.run(300,show='xx'); cmp(g,'then came on deck'); g.T('set the jib'); g.run(300,show='xx'); cmp(g,'then set it')
def r2():
    g=at_sea(ship); nm=g.w.people.captain.name; g.w.world_order(f'aboard: {nm} is hurt'); g.run(60,show='xx'); g.T('go below to the surgeon','set the jib'); g.run(1200,show='xx'); cmp(g,'below to the surgeon')
def r3():
    "a real game by its scenario file"
    from freesail.ui.server import prepare_game,server_parser
    w=prepare_game(server_parser().parse_args(['--scenario','data/scenarios/merchant-schooner-plymouth.yaml']),say=lambda _:None); g=G(w); g.W(); print(w.people.captain.mirror is not None)
    g.run(8*3600,show='xx'); g.T('sleep'); g.run(900,show='xx'); g.T('heave to'); g.run(300,show='xx'); cmp(g,'scenario')
def deck():
    "is he told he is below"
    g=at_sea(ship); n=len(g.w.log); g.T('draft a book "a": b'); print([e.kind+': '+e.text for e in list(g.w.log)[n:]]); g.run(600,show='.')
def seat():
    from freesail.agents.seat import seat_player
    pass
def r4():
    g=at_sea(ship,9); g.run(5*3600,show='xx'); g.T('sleep'); g.run(900,show='xx'); g.T('set the jib'); g.run(300,show='xx'); cmp(g,'by day: slept, an order refused from the cabin')
def r5():
    "slept by day, rested, nothing typed since"
    g=at_sea(ship,9); g.run(5*3600,show='xx'); g.T('sleep'); g.run(3*3600,show='xx'); cmp(g,'by day: woke rested')
def bed():
    "turned in from the cabin; and the day's meals below"
    g=at_sea(ship,9); g.run(5*3600,show='xx'); g.T('go below','sleep'); g.run(3*3600,show='xx'); g.W(); g.T('sleep')
SC=dict(r4=r4,r5=r5,bed=bed,r1=r1,r2=r2,r3=r3,deck=deck)
try: SC[which]()
except Exception: traceback.print_exc(limit=6)
