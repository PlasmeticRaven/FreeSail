# the rule of 96c0f7c6 and that of 6e2282ca asked of the same lines, second by second, over random orders: where do they differ?  both.py SHIP SEEDS
import sys,random; sys.path.insert(0,'.')
from freesail.agents import harness as H
from tests.test_officer import _hands_officer
new=H.Harness._hands_in; diff=[]; n=[0,0]
def old(self,lines):
    mine=[self.station.name,self.agent.seatings]
    for e in reversed(lines):
        if e.kind=='evolution.waiting' and list((e.data or {}).get('told') or ())==mine: return (H.WANTS_HANDS,e) if self._reaches(e) else None
def both(self,lines):
    a,b=old(self,lines),new(self,lines); n[0]+=1; n[1]+=b is not None
    if a!=b: diff.append((a and a[1].text[:80],b and b[1].text[:80],[(e.tick,e.kind,(e.data or {}).get('subject')) for e in lines if (e.data or {}).get('told')]))
    return b
H.Harness._hands_in=both
ALL=["set the mainsail","take in the mainsail","set the topgallants","furl the topgallants","reef the topsails","brace the yards square","brace the yards sharp up","sound the well","set the topsails","set plain sail"]
man=0; win=[0,0,0,0]
for s in range(int(sys.argv[2])):
    r=random.Random(s); o=tuple(r.choice(ALL[4:7]+ALL[:2]+["trim the sails","square the yards"][:0]) for _ in range(r.randint(3,5)))
    try: w,h,ans,woken=_hands_officer(o,sys.argv[1])
    except Exception as e: print('no',s,type(e).__name__,str(e)[:80]); continue
    w.run(2); h.stand_by('eight bells'); t0=w.clock.tick; m=0
    for _ in range(700):
        k=len(w.log); was=h.agent.standing_by; w.run(1); ls=[w.log[i] for i in range(k,len(w.log))]
        if any(e.kind=='evolution.manned' for e in ls) and was: m+=1; bad=not h.agent.standing_by and not any(e.kind=='agent.resumed' for e in ls); woke=[e.text[:110] for e in ls if e.kind=='agent.resumed']; man+=bool(woke) and 'not the hands' not in woke[0]
        if not h.agent.standing_by: h.stand_by('eight bells')
    H.Harness._hands_in=new; L=list(w.log); T=[(e.tick,e.kind.split('.')[1],e.data['evolution'],e.data['subject']) for e in L if (e.data or {}).get('told')]
    for i in range(len(L)):
        for j in (i+30,i+90,len(L)):
            a,b=old(h,L[i:j]),new(h,L[i:j]); win[0]+=a is not None; win[1]+=a is not None and b is None; win[2]+=b is not None and a is None
            if a and not b and not any(e.kind=='evolution.manned' and e.tick>=a[1].tick for e in L[i:j]): win[3]+=1
    H.Harness._hands_in=both; print(T)
    print(s,o,'manned',m,'woken',len(woken()),flush=True)
print(sys.argv[1],'asked',n[0],'ends a stand-by',n[1],'differ',len(diff),diff[:3],'windows: old fires, of them passed over, new alone, passed over with no hands come',win,'woken at a manned line for another reason',man)
