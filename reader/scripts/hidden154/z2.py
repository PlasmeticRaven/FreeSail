import sys,os,traceback; sys.path.insert(0,os.getcwd())
from datetime import datetime
from freesail.api.session import make_world; from freesail.core.world import Scenario
def t(lab,pos,orders,n=180,sub=()):
    try:
        w=make_world(7,'data/ships/frigate-36.yaml',Scenario(start_time=datetime(1805,6,12,10,0),position=pos,region='channel-west',ports=['falmouth'],wind_from_deg=270,wind_speed_kn=8)); 
        for o in sub: w.submit(o)
        w.run(5)
        for o in orders: e=w.world_order(o,'t'); print('   ',e.text[:150])
        w.run(n); print(lab,'ran; in sight',[i['words'][:60] for i in w.readings['strangers']['items']])
        return w
    except Exception as ex: print(lab,'STOPPED',type(ex).__name__,ex,'| at',traceback.extract_tb(ex.__traceback__)[-1].name, [f.name for f in traceback.extract_tb(ex.__traceback__)][:9])
P5={'lat_deg':49.985,'lon_deg':-5.07}
t('A ship put at 50 0 N 5 5.4 W at anchor','' or P5,['ship: a merchant brig "X" of Britain at 50 0 N 5 5.4 W, lying at anchor'])
t('A ship put at 50 0 N 5 5.4 W, under way',P5,['ship: a merchant brig "X" of Britain at 50 0 N 5 5.4 W, bound for Falmouth, intent: bound for Falmouth'])
t('two, the one west of the other',P5,['ship: a merchant brig "X" of Britain at 50 0 N 5 5.1 W, lying at anchor','ship: a merchant brig "Y" of Britain at 50 0 N 5 5.4 W, lying at anchor'])
t('we start at 50 0 N 5 5.1 W, hove to',{'lat_deg':50.0,'lon_deg':-5.085},['ship: a merchant brig "X" of Britain at 50 0 N 5 5.7 W, lying at anchor'],sub=('heave to',))
t('we start there, a ship in the first second',{'lat_deg':50.0,'lon_deg':-5.085},['ship: a merchant brig "X" of Britain at 49 59 N 5 5.1 W, lying at anchor'])
t('we at anchor there',{'lat_deg':50.0,'lon_deg':-5.085},['ship: a merchant brig "X" of Britain at 50 0 N 5 6 W, bound for Falmouth, intent: bound for Falmouth'],sub=('let go the best bower',),n=600)
