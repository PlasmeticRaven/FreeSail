import os
s=open(os.environ['S']+'/h/q.py').read()
if not os.path.exists('tests/test_visitor_ashore.py'): s=s.replace('from tests.test_visitor_ashore import at_falmouth','def at_falmouth():\n    w=port(("Lynx",)); return w,by(w)["Lynx"]')
exec(s[:s.index("if __name__=='__main__'")])
w,l=start()
if which=='model': h=model(l)
w.submit('send the boat to the Lynx with the captain'); w.run(3600*5); wh(w); pope=l.people.captain; me=caps(w)[w.ship.name] if w.ship.name in caps(w) else None
for x in('where am i','eat','sleep'): P(w,x); print('     Pope',pope.name,pope.where,getattr(pope.needs,'asleep',None))
w.run(300); wh(w)
