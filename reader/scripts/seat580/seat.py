import sys,os,argparse,json,tempfile; sys.path.insert(0,os.getcwd()); sys.path.insert(0,os.getcwd()+'/tests')
from pathlib import Path
from test_agent_api import WEIGHTS, Game, _door, _granted, _reply
from freesail.ui import console; from freesail.world import seats; from freesail.world.orders import director_seats; from freesail.core import replay
KEY="own/officer of the watch"; O="officer of the watch"
tmp=Path(tempfile.mkdtemp(dir=os.environ['S']+'/st')); N=[0]; REC=[None]
def q(w,t): e=w.world_order(t); print(f"   [director] {t[:80]} -> {e.data.get('result')}: {e.text[:330]}"); return e
def st(g,t):
    w=g.world; s=director_seats(w).get(KEY); h=w.agents.get(O)
    print(f"  {t}: tick {w.clock.tick}; seat {'THERE' if s else 'GONE'}; {seats.used_words(w,KEY,s) if s else ''}; station {'released: '+str(h.agent.released_reason)[:90] if h and h.agent.released else 'held' if h else '-'}; director told: {seats.spending_words(w)!r}")
def wordy(g):
    w=g.world
    for f in ('seats_words','list_words','held_words','listing','seat_lines','words'):
        if hasattr(seats,f): 
            try: print('    ',f,'->',getattr(seats,f)(w))
            except Exception as e: print('    ',f,type(e).__name__,e)
def begin(budget='1 hours',mins=10):
    N[0]+=1; d=tmp/f'g{N[0]}'; d.mkdir(); g=Game(d); _granted(g,WEIGHTS,seats=3); q(g.world,f'seat: {WEIGHTS} as officer for {budget}')
    a=_door(g,'officer',WEIGHTS); _reply(g,'officer',a['key'],'',('stand_by',{'until':'ten minutes'})); g.driver.tick(mins*60); g.world.consent_records_dir=str(g.records); REC[0]=str(g.records); return g
def night(g,name='night',how='checkpoint',until=None):
    sv=g.driver.save(name); p=Path(sv.data['path'])
    if how=='replay': replay.checkpoint_path(p).unlink()
    w,_=console.start_world(argparse.Namespace(load=str(p),until=until,replay_anyway=True,scenario=None)); r=w.load_report
    print('   -- saved, closed, opened by',r.how,'|',' / '.join(r.words)[:200])
    for l in (console.loaded_words(w) if hasattr(console,'loaded_words') and 0 else []): print(l)
    N[0]+=1; d=tmp/f'g{N[0]}'; d.mkdir(); import shutil; shutil.copytree(REC[0],d/'consent'); g2=Game(d,world=w); g2.world.consent_records_dir=REC[0]; return g2
def session(g):
    a=_door(g,'officer',WEIGHTS); print('   a session comes:',a.get('words','')[:330] if isinstance(a,dict) else a); _reply(g,'officer',a['key'],'',('stand_by',{'until':'ten minutes'})); return a
if __name__=='__main__' and len(sys.argv)<4:
    how=sys.argv[1]
    print('######## the owner\'s night, by',how); g=begin(); st(g,'evening'); g=night(g,how=how); st(g,'next day, opened'); g.driver.tick(1800); st(g,'half an hour on, nobody there'); g.driver.tick(3*3600); st(g,'three hours on')
    if director_seats(g.world).get(KEY): session(g); st(g,'the session there'); g.driver.tick(49*60); st(g,'49 minutes on'); g.driver.tick(3*60); st(g,'52 minutes on')
    else: print('   the seat is gone before any session came')
    print('######## closed twice, and a third time with the session in the middle'); g=begin(); g=night(g,'a',how); g.driver.tick(4000); g=night(g,'b',how); g.driver.tick(4000); st(g,'twice closed')
    if director_seats(g.world).get(KEY): session(g); g.driver.tick(1200); st(g,'20 minutes of it'); g=night(g,'c',how); g.driver.tick(4000); st(g,'closed again, and an hour'); session(g); g.driver.tick(29*60); st(g,'29 minutes of the last'); g.driver.tick(120); st(g,'31')
    print('######## nobody ever comes: what can be done'); g=begin(); g=night(g,'x',how); g.driver.tick(24*3600 if len(sys.argv)>2 else 7200); st(g,'left'); q(g.world,f'seat: {WEIGHTS} as officer for 1 hours'); q(g.world,'seat again: officer'); q(g.world,'unseat: officer'); st(g,'unseated'); q(g.world,f'seat: {WEIGHTS} as officer for 1 hours')
    print('######## numbers'); g=begin('20 samples',1); q(g.world,'unseat: officer')
    for n in('half hours','zero hours','0 hours','half samples','one-half hours','a hours','half an hour','1.5 hours','one hours','-1 hours'): q(g.world,f'seat: {WEIGHTS} as officer for {n}'); g.world.world_order('unseat: officer') 
