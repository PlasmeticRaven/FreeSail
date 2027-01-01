import sys,os; sys.path.insert(0,os.getcwd())
from tests.test_sail_by_name import _lying_to,_point,_id_of
for a,b in((5.3,6.3),(5.5,6.2),(5.6,6.6)):
    w=_lying_to(("frigate",30.0,a),("frigate",30.0,b)); it=[(i['id'],i['relative'],i['bearing'],i['estimate'],i['known'][:12]) for i in w.readings['strangers']['items']]; print(it)
    for i in w.readings['strangers']['items']:
        t=f"the sail {i['relative']}, bearing {i['bearing']}, distant {i['estimate']}"; print('   ',t,'->',str(w.lookout.sail_named(t,w).feature.modern),'(hers',i['id']+')')
