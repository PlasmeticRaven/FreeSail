# COUNT: who comes to the rule of hail and is refused by it; noted, and the refusal left as it is
import freesail.orders.stations as ST, os
_o=ST._within_hail
def f(ship,text,verb):
    try: return _o(ship,text,verb)
    except Exception as e:
        open(os.environ['S']+'/ef/hail.log','a').write((os.environ.get('PYTEST_CURRENT_TEST') or '?')+' | '+str(text)[:60]+' | '+str(e)[:160]+'\n'); raise
ST._within_hail=f
