exec(open('probe-388.py').read())
import io,contextlib
from freesail.agents.harness import Harness
from freesail.agents.fake import Fake
from freesail.agents.model import Reply
from freesail.agents.remote import make_station
def q(f):
    with contextlib.redirect_stdout(io.StringIO()): return f()
a=q(W); a.end('close'); b=q(lambda:W(a.t,load(a.save(),'checkpoint'),give=False)); w=b.g.world
x=Harness(w,make_station(w,'second officer',None),Fake([Reply()],loop=True)); x.save_fn=lambda *_:None; x.start()
for o in ('second officer, you have the deck','the second officer has the deck','give the deck to the second officer','you have the deck'):
    if say(b,o).kind!='order.rejected': break
print('  second officer has the deck:',x.agent.has_deck); say(b,'I have the deck'); print('  second officer has the deck:',x.agent.has_deck); b.g.driver.tick(60)
b.sit(); print('  the first, seated again:',b.held()); print('  ',[e.text for e in w.log if 'takes the station again' in e.text][-1][-200:])
print('== hours on'); a=q(W); a.end('close'); b=q(lambda:W(a.t,load(a.save(),'checkpoint'),give=False)); b.g.world.run(6*3600); b.sit(); print('  six hours on:',b.held(),[l for l in b.brief.split('\n') if 'have the deck, since' in l][:1]); print('  then:'); say(b,'I have the deck'); say(b,'you may not tack ship'); print('  ',b.held())
