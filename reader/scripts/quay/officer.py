# the other way about: the captain ashore, an officer aboard speaks to the captain
import sys,os; sys.path.insert(0,os.getcwd())
from tests.test_orders_places import in_falmouth,until
w=in_falmouth(); m=w.people.captain; w.submit('go ashore'); until(w,lambda:m.where=='shore' and not w.dealings.boat.away)
from freesail.agents.seat import seat_player
s=seat_player(w,'officer'); print(s.route(f'tell {m.name}: all is well').text[:260])
