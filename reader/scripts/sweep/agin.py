# truth 7-297's own words asked at the Sound's new mark, one by one; and its last road, six hours at anchor in the north-wester
import sys,os; sys.path.insert(0,os.getcwd())
import tests.test_known_truths as K,inspect
s=inspect.getsource(K.test_truth_7_297_agincourt_sound_holds_a_fleet_in_a_north_wester).replace('41.1870','41.1883').replace('9.3790','9.3735')
s=s.replace('assert to_land is not None and to_land < 4000.0, (bearing, to_land)','print(bearing,to_land)').replace('assert room >= 120, room','print("room",room)').replace('assert not [e for','print("dragged or aground",[e.kind for').replace('or "aground" in e.kind]','or "aground" in e.kind])')
g=dict(vars(K)); g['AGINCOURT_SOUND']=(41.1883,9.3735); exec(s,g); g['test_truth_7_297_agincourt_sound_holds_a_fleet_in_a_north_wester'](); print('all the rest holds')
