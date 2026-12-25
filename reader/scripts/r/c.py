import os; src=open(os.environ['S']+'/r/b.py').read(); exec(src[:src.index("SC=dict(alarm")])
from freesail.agents import Fake,Harness,SamplingPolicy,call,reply,tools
from freesail.agents.agent import captain as CAPT, officer as OFF
from freesail.agents.model import DATA
def model(w,make,when='eight bells',acts=None):
    h=Harness(w,make(SamplingPolicy.in_lockstep(600,'notable','urgent'),world=w),Fake(acts or [],loop=bool(acts),when_done=reply("",call("stand_by",until=when))),save=lambda a,b:None); h.model_name,h.door='the fake','runner'; h.start(); return h
def S1(g,h,x,tool='submit_order',**k):
    try: r=tools.call(g.w,h.station.name,tool,{'text':x} if tool=='submit_order' else k)
    except Exception as e: r='EXC '+repr(e)[:200]
    print(f"  {g.t()} [{h.station.name}] {tool} {x or k} -> {one(getattr(r,'text',r),420)}")
def notices(h,n=8):
    out=[]
    for t in h.turns[-n:]:
        if t.role==DATA and isinstance(t.content,dict):
            c=t.content; out.append({k:c.get(k) for k in('you','who','notices','needs','where') if c.get(k)})
    for o in out[-3:]: print('     sample:',one(o,600))
def mcap():
    "a model captain: write, below, noon, sleep"
    g=at_sea(ship,10); state={'n':0}
    script=['write','stay','asleep']
    def act(last,turns):
        return reply("",call("stand_by",until="a glass"))
    h=model(g.w,CAPT,acts=[act]); g.run(60)
    S1(g,h,'draft a book "the passage": We made the Lizard.'); S1(g,h,'where am i'); g.run(2400,show='person|master'); notices(h); g.W('after writing'); S1(g,h,'set the jib'); S1(g,h,'come on deck'); S1(g,h,'set the jib')
    S1(g,h,'go below'); g.run(3*3600,show='person|master'); notices(h); g.W('noon past, below'); S1(g,h,'take in the jib'); S1(g,h,'come on deck'); g.W()
def msleep(called=False):
    g=at_sea(ship,20); st={'k':0,'s':[]}
    def act(last,turns):
        if st['k']==1: st['k']=2; return reply("",call("stand_by",until="asleep below until called"))
        return reply("",call("stand_by",until="a glass"))
    h=model(g.w,CAPT,acts=[act]); g.run(3*3600,show='xx'); st['k']=1; g.run(2400,show='agent'); g.W('turned in?')
    if called: g.w.record(Severity.URGENT,'lookout.breakers','Breakers right ahead!'); g.run(120,show='agent|urgent'); notices(h); g.W('called')
    else: g.run(4*3600,show='agent'); notices(h,40); g.W('rested')
    S1(g,h,'set the jib'); S1(g,h,'where am i'); S1(g,h,'come on deck'); S1(g,h,'set the jib'); g.W()
def mcalled(): msleep(True)
def officer():
    "the player captain asleep/ below; a model officer with the deck reports and calls"
    g=at_sea(ship,20); h=model(g.w,OFF); g.run(120); g.T('you have the deck','go below'); g.run(120,show='xx'); S1(g,h,'call the captain'); S1(g,h,'tell the captain the wind is backing'); g.run(180,show='.'); g.W('told below')
    g.run(3*3600,show='xx'); g.T('sleep'); g.run(600,show='xx'); g.W('asleep'); S1(g,h,'tell the captain the land is close'); S1(g,h,'send for the captain'); S1(g,h,'call the captain'); S1(g,h,'','say',text='Captain, breakers ahead!'); g.run(180,show='.'); g.W('called by the officer?'); g.T('put her about'); g.W()
def left():
    "a model captain below stands down; the rules captain after"
    g=at_sea(ship,10); h=model(g.w,CAPT); g.run(60); S1(g,h,'go below'); g.W(); h.stand_down('done for the day'); g.run(26*3600,show='xx'); g.W('a day after, nobody seated'); 
def saves():
    for stage in('writing','below','asleep','woke'):
        g=at_sea(ship,22 if stage in('asleep','woke') else 10)
        if stage=='writing': g.T('draft a book "a": b'); g.run(120)
        if stage=='below': g.T('draft a book "a": b'); g.run(900)
        if stage in('asleep','woke'): g.run(3*3600,show='xx'); g.T('sleep'); g.run(900,show='needs')
        if stage=='woke': g.run(4*3600,show='needs'); 
        g.W(stage)
        for road in('checkpoint','replay'):
            x=g.reload(road); x.W(stage+' '+road); x.T('where am i'); x.run(900); x.T('set the jib','come on deck','set the jib'); x.W()
SC=dict(mcap=mcap,msleep=msleep,mcalled=mcalled,officer=officer,left=left,saves=saves)
try: SC[which]()
except Exception: traceback.print_exc(limit=5)
