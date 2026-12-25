# is the leaving's own save written when its note fails, between two seconds?
import sys; sys.path.insert(0,'.')
from tests.test_leaving_in_a_broken_second import *
from tests.test_leaving_in_a_broken_second import _held
for fail in (False,True):
    w=frigate_world(); h=_held(w,'second officer',every=30); w.run(30); s=[]; h.save_fn=lambda *a: s.append(a[1]); real=h.note
    def bad(*a,**k):
        if fail and k.get('kind')=='agent.opted_out': raise Broken(SAID)
        return real(*a,**k)
    h.note=bad
    try: h.door_act('leave','Enough','the opt_out tool',True)
    except Exception as e: print('raised',e)
    print('note fails',fail,'| released',h.agent.released,'| saves written',s,'| log',[e.text[:60] for e in w.log.all() if e.kind=='agent.opted_out'])
