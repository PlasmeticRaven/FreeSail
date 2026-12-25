# the scene of the test played by itself: what each order says from the quay, whether a boat goes, and whether the words are true
import sys,os; sys.path.insert(0,os.getcwd())
from tests.test_orders_places import in_falmouth,until
T=lambda e:e.kind+': '+' '.join(e.text.split())[:330]
w=in_falmouth(); m=w.people.captain
print('aboard:',T(w.submit('tell the mate we sail on the morning tide')))
print(T(w.submit('go ashore'))); until(w,lambda:m.where=='shore' and not w.dealings.boat.away); print('he is',w.people.state_words(m))
mate=w.people.find('the mate'); print('the mate',mate and (mate.name,mate.where,mate.aboard))
for o in('send the boat ashore','send the boat ashore for the prices','send the boat','tell the mate we sail on the morning tide',f'tell {mate.name if mate else "the mate"} to send the boat','tell the mate: send the boat ashore','call the mate','weigh','heave the log'):
    n=len(w.log); e=w.submit(o); w.run(120); print(f'- {o}\n   ',T(e),'| boat away',w.dealings.boat.away)
print('come aboard:',T(w.submit('come aboard')),'| boat away',w.dealings.boat.away); until(w,lambda:m.aboard and not w.dealings.boat.away); print('he is',w.people.state_words(m),m.aboard)
w.run(7200); print('again ashore:',T(w.submit('go ashore'))); until(w,lambda:m.where=='shore' and not w.dealings.boat.away); print('hire a waterman:',T(w.submit('hire a waterman'))[:120]); until(w,lambda:m.aboard); print('he is',w.people.state_words(m),m.aboard)
