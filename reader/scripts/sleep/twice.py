# called up, then back to bed, called again; called while writing; woken rested in the cabin and then called (awake); save asleep in the cabin, called, every road
import os,sys; ship=sys.argv[1]; src=open(os.environ['S']+'/s/beds.py').read(); exec(src[:src.index("for frm in(")])
g,h,c=bed('cabin'); 
for i in(1,2):
    g.w.record(Severity.URGENT,'land.close',f'Breakers right ahead! {i}'); g.w.run(60); print('called',i,c.where,repr(c.needs.asleep)); _behind(g.w,c.needs,awake=10); g.T('go below','sleep'); g.w.run(300)
g.run(3*3600,show='xx'); print('rested',c.where,repr(c.needs.asleep)); g.w.record(Severity.URGENT,'land.close','Breakers right ahead! 3'); g.w.run(60); print('called awake in the cabin: ',c.where); g.T('put her about','come on deck')
g.T('draft a book "a": b'); g.w.run(30); g.w.record(Severity.URGENT,'land.close','Breakers right ahead! 4'); g.w.run(900); print('called at the writing:',c.where); g.T('where am i')
