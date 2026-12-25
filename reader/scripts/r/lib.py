import sys,os,traceback,re
sys.path.insert(0,os.getcwd())
from datetime import datetime
from freesail.api.session import make_world, ship_factory
from freesail.core import replay
from freesail.core.world import Scenario
from freesail.world import movement as M
from freesail.ui.server import Driver
from tests.test_knowledge import OFF_THE_LIZARD
def at_sea(ship,hour=10,minute=0,pos=None,wind=12.0,day=10,**kw):
    w=make_world(7,f"data/ships/{ship}.yaml",Scenario(start_time=datetime(1805,6,day,hour,minute),wind_from_deg=225.0,wind_speed_kn=wind,gustiness=0.0,variability=0.0,ship_heading_deg=250.0,position=pos or OFF_THE_LIZARD,chart="channel-west",glass=True,**kw))
    return G(w)
one=lambda t,n=300:' '.join(str(t).split())[:n]
class G:
    def __init__(s,w):
        s.w=w; s.d=Driver(w,compression=60.0); s.seen=[]; s.d.add_listener(s.hear); s.w.run(60); s.w.people.captain; s.n=len(w.log); s.quiet=False
    def hear(s,m):
        if m.get('type')=='event': s.seen.append(m['event'])
    def T(s,*xs):
        r=None
        for x in xs:
            try: r=s.d.submit(x); print(f"  {s.t()} > {x}\n        {r.kind}: {one(r.text)}"); s.tell(r)
            except Exception as e: print(f"  > {x} EXC {type(e).__name__} {str(e)[:200]}"); traceback.print_exc(limit=3)
        s.n=len(s.w.log); return r
    def t(s): return str(s.w.clock.ship_time)[11:16]
    def run(s,sec,show=r'person|master|captain|needs|health|nav\.(days|noon|sight|lunar)|order.rej|collapsed|urgent'):
        for _ in range(int(sec//60)): s.w.run(60); s.watch()
        for e in list(s.w.log)[s.n:]:
            if re.search(show,e.kind) or e.severity.value=='urgent': print(f"     [{str(e.ship_time)[11:16]}] {e.kind} ({e.severity.value}): {one(e.text,260)}")
        s.n=len(s.w.log)
        s.told()
    def told(s):
        for e in s.seen:
            if e.get('kind','').startswith('needs'): print('     [told]',e.get('kind'),one(e.get('text'),300))
        s.seen=[]
    def tell(s,r):
        for e in s.seen:
            if e.get('kind','').startswith(('needs','order.heard')) and one(e.get('text'))!=one(getattr(r,'text','')): print('        [told]',e.get('kind'),one(e.get('text'),300))
        s.seen=[]
    def ok(s,verb='set',obj='sail'):
        try: M.check(s.w.ship,verb,obj); return True
        except Exception as e: return str(e)[:90]
    def state(s):
        w=s.w; c=w.people.captain; nav=w.navigation if hasattr(w,'navigation') else w.nav; m=nav.master
        wai=M.where_am_i(w,c); deck=c.where in M.DECK_PLACES
        return c,m,wai,deck
    bad=0
    def watch(s):
        c,m,wai,deck=s.state(); ok=s.ok(); asleep=bool(getattr(c.needs,'asleep','')) if c.needs else False
        probs=[]
        if c.where!=c.place and not (c.where=='quarterdeck' and c.place=='deck'): probs.append(f'where {c.where} place {c.place}')
        if deck!=(ok is True): probs.append(f'deck {deck} order {ok}')
        a='quarterdeck' in wai or 'on the deck' in wai
        if a!=deck: probs.append(f'where am i {wai[:60]} deck {deck}')
        if c.mirror is m and not m.occupied and ((s.nav().where_the_master_stands() if hasattr(s.nav(),'where_the_master_stands') else m.place)=='on deck')!=deck: probs.append('reckoning '+m.place)
        if probs!=getattr(s,'lp',[]): print('     !!',s.t(),probs); s.lp=probs
    def nav(s): return getattr(s.w,'navigation',None) or s.w.nav
    def W(s,note=''):
        c,m,wai,deck=s.state(); print(f"   == {s.t()} {note} captain {c.where}/{c.place} {'at '+c.task if c.occupied else ''} asleep={getattr(c.needs,'asleep','') if c.needs else ''} | master {m.name} place={m.place} {'at '+m.occupied_with if m.occupied else ''} | deck order: {s.ok()} | {one(wai,120)}"); s.watch()
    def reload(s,road):
        import tempfile; p=tempfile.mktemp(suffix='.json'); r=replay.save_to_file(s.w,p)
        from pathlib import Path
        if road=='replay': Path(p).with_suffix('.checkpoint').unlink()
        x,rep=replay.load_report(p,ship_factory); g=G.__new__(G); g.w=x; g.d=Driver(x,compression=60.0); g.seen=[]; g.d.add_listener(g.hear); g.n=len(x.log); print('   -- loaded by',rep.how); return g
