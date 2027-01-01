"""Saves with the captain asleep, the deck given by word, a yes given and not used, a question waiting. saves.py K make|open DIR"""
import sys,json,pathlib; exec(open(sys.argv[1]+'/scene.py').read()); O=pathlib.Path(sys.argv[3]); O.mkdir(parents=True,exist_ok=True)
L=lambda w:[[e.tick,e.kind,e.text] for e in w.log if e.kind not in ('agent.stood_by','agent.resumed','agent.journal')]
def deck(w): h=(w.agents or {}).get(OFF); a=getattr(h,'agent',None); return None if a is None else [bool(a.has_deck),bool(a.general),[x[1] for x in a.leaves or ()]]
def on(w):
    w.__dict__.pop('_heard',None); T=[]; w.needs.listeners.append(lambda e:T.append(e.text)); out=[]
    for who,o,k in (('captain','who has the deck',5),('captain','tell the officer yes',5),('captain','I have the deck',60),('captain','you have the deck',60)):
        out.append(w.submit(o,actor=who).text if who!='captain' else w.submit(o).text); w.run(k); out.append(deck(w))
    return json.loads(json.dumps([out,T,L(w)]))
base=None
def script(words):
    from freesail.agents import call
    stand=reply('',call('stand_by',until='a glass')); return Fake([reply('',call('submit_order',text=words)),stand] if words else [stand],when_done=stand)
def make(name,*orders):
    global base
    if base is None: base=world([],start='1805-06-12T08:00'); base.submit('heave to'); base.submit('how am I'); base.run(int(13.5*3600))
    w=replay.trial_copy(base,raising=True); q=next((o[2:] for o in orders if isinstance(o,str) and o.startswith('O:')),''); h=Harness(w,AG.officer(SamplingPolicy.in_lockstep(600,'notable','urgent'),world=w),script(q)); h.model_name,h.door='the stand-in','runner'; h.start(); w.run(5)
    for o in orders:
        if isinstance(o,int): w.run(o)
        elif o.startswith('O:'): w.run(5)
        else: e=w.submit(o); print('  ',o,'->',e.text[:120])
    f=O/(name+'.json'); replay.save_and_say(w,f); d=deck(w); n=json.loads(json.dumps(L(w))); json.dump([d,n,w.people.captain.where,on(w)],open(O/(name+'.end'),'w')); print(name,d)
if sys.argv[2]=='make':
    make('asleep','turn in',600); make('asleep-deck-by-word','Mr Pearce, you have the deck','turn in',600); make('deck-and-general','Mr Pearce, you have the deck','you may work the ship',600)
    make('a-yes-not-used','O:ask the captain may I make the signal to tack?','tell the officer yes',60); make('a-question-waiting','O:ask the captain may I fill away?',60)
else:
    for f in sorted(O.glob('*.json')):
        d,n,where,end=json.load(open(f.with_suffix('.end')))
        for road in ('checkpoint','transcript','acts'):
            try:
                if road=='checkpoint': c,r=replay.load_report(f,ship_factory); how=r.how
                else: c=replay.replay(json.loads(f.read_text()),ship_factory,road=dict(transcript=replay.BY_TRANSCRIPT,acts=replay.BY_ACTS)[road]); how=road
                same=(json.loads(json.dumps(L(c)))==n,json.loads(json.dumps(deck(c)))==d,c.people.captain.where==where); b=on(c); D=[(x,y) for x,y in zip(b[0]+b[1],end[0]+end[1]) if x!=y][:2] or [(x,y) for x,y in zip(b[2],end[2]) if x!=y][:1]
                print(f.stem,how,'| log, deck, place the same at the save',same,'| played on the same',b==end,str(D)[:420] if b!=end else '',flush=True)
            except Exception as e: print(f.stem,road,'FAILED',repr(e)[:260])
