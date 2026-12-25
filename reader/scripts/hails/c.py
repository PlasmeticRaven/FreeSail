from lib import *
# the answer to the director's words; the quiet talk joined by the officer; a working director
from pathlib import Path
exec(Path(__file__).with_name('b.py').read_text().split("def allshown")[0].split("import re")[1])
P=lambda *a:print(*a)
def hail(hull,name,words): return hull.submit(f"hail the {name}: {words}",actor="the captain")
P('== answers to the director\'s own words')
w=load(ck); dh=director(w,"a watch"); A=K.station_world(w,"Anna")[1]
def step(label,f):
    if not dh.agent.standing_by: again(w,dh,"a watch")
    at=w.clock.tick; r=f(); w.run(3); wk=woke(dh,at); P(f"  {label}: {str(getattr(r,'text',r))[:150]} -> {'WOKEN: '+str(wk[0].get('reason')) if wk else 'not woken'}")
    if wk: P('       word:',str(wk[0].get('word'))[:260],'| heard:',[h[:80] for h in wk[0].get('heard') or []])
step('hail 1',lambda:hail(A,'Bess','what ship is that?'))
step('hail 2 at once',lambda:hail(A,'Bess','what news?'))
step('director speaks for the Bess',lambda:D.direct(w,'say as the captain of the Bess: "The Bess, for Falmouth. And you?"',by='t'))
step('hail 3 (answers it)',lambda:hail(A,'Bess','the Anna, for Falmouth'))
step('hail 4',lambda:hail(A,'Bess','good day to you'))
step('player asks',lambda:w.submit(HAIL))
step('director speaks for the Nancy',lambda:D.direct(w,'say as the captain of the Nancy: "And who are you, sir?"',by='t'))
step('player answers',lambda:w.submit("hail the brig: his Majesty's frigate Amazon"))
step('player again',lambda:w.submit("hail the brig: good day"))
P('== a director at work (a turn in flight) and asleep on other waits')
for u in("a watch","10 minutes","a sail sighted","a hail answered","a word"):
    w=load(ck); dh=director(w,u); at=w.clock.tick; w.submit(HAIL); w.run(3); P('  waiting on',repr(u),dh.agent.standing_by or 'awake now','->',[x.get('reason') for x in woke(dh,at)])
P('== never standing by, sampled by the glass only')
w=load(ck); dh=seat_director(w,Fake([],when_done=Reply()),every=600); w.run(5)
A=K.station_world(w,"Anna")[1]; at=w.clock.tick
hail(A,'Bess','far word one'); w.submit("hail the brig: near word one"); w.run(200); hail(A,'Bess','far word two'); w.run(200); hail(A,'Bess','far word three'); w.run(900)
for t in woke(dh,at): P('  ',t['tick'],t.get('reason'),'| word',str(t.get('word'))[:500] ,'| heard',[x[:110] for x in t.get('heard') or []])
