"""Reads and prints. Fault 388's officer, by the game's own doors and the captain's own words, behind stand-ins."""
import sys,json,tempfile,shutil; from pathlib import Path
sys.path.insert(0,'.'); sys.path.insert(0,'tests')
from test_claude_door import MODEL, OTHER_MODEL
from test_kept_seat import BRIEF, OFFICER, read_whole
from test_mcp_server import Game
from freesail.agents import consent
from freesail.agents import mcp_server as M
from freesail.agents.remote import GameClient, DeskError
from freesail.api.session import ship_factory
from freesail.core import replay
NEW=hasattr(__import__('freesail.agents.remote',fromlist=['Desk']).Desk,'harbour_mcp_stops')
def yes(t,m): consent.Record(m,'t','2026-10-23',consent.YES,answer='Yes.',drill='passed').write(t/'consent')
class W:
    def __init__(s,t=None,world=None,give=True,model=MODEL):
        s.t=t or Path(tempfile.mkdtemp()); yes(s.t,MODEL); yes(s.t,OTHER_MODEL)
        s.g=Game(s.t,world=world) if world is not None else Game(s.t)
        if give:
            s.sit(model)
            for x in ('you have the deck','you may work the ship','you may tack ship','you may wear ship'): print('   captain:',x,'->',s.g.world.submit(x).kind)
            s.b.serve('stand_by',{'until':'eight bells'})
    def sit(s,model=MODEL):
        try:
            s.launch=s.g.driver.desk.reserve_harbour_mcp('officer','',model); c=GameClient('http://localhost:8000','officer',http=s.g.http)
            s.b=M.Bridge(c,model,wait=0.0,tell_owner=lambda t:None,harbour_mcp=s.launch); s.brief=read_whole(s.b,s.b.serve('get_brief',{})); return True
        except DeskError as e: print('   REFUSED',e.words[:200]); s.brief=''; return False
    @property
    def h(s): return s.g.world.agents[OFFICER]
    def held(s,h=None): a=(h or s.h).agent; return dict(deck=a.has_deck,general=a.general,leaves=a.leaves_said(),released=a.released)
    def show(s,l):
        print('  ',l,s.held()); 
        for e in [e for e in s.g.world.log if e.kind.startswith('agent.sta') or e.kind.startswith('agent.sto')][-2:]: print('      LOG:',e.text)
        i=s.brief.find('the deck, since'); print('      BRIEF:',s.brief[max(0,i-10):i+60].replace('\n',' ') if i>0 else 'no deck in it','| general in brief:','general authority to work' in s.brief)
    def end(s,how):
        d=s.g.driver.desk
        if how=='close' and NEW: d.harbour_mcp_stops(s.launch,closing=True)
        if how!='killed': s.b.close()
        if NEW: d.close_harbour_mcp(s.launch,by_itself=how in('itself','killed'))
        else: d.close_harbour_mcp(s.launch)
    def save(s,n='k'):
        p=s.t/f'{n}.json'
        with s.g.driver.lock: replay.save_to_file(s.g.world,p)
        return p
def load(p,road):
    if road=='replay':
        q=p.with_name(p.stem+'-r.json'); shutil.copy(p,q); p=q
    w,rep=replay.load_report(p,ship_factory); return w
def say(w,x): e=w.g.world.submit(x); print('   captain:',x,'->',e.kind,'|',e.text[:150]); return e
