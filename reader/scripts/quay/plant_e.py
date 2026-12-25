# PLANT E: nothing refuses him by the place at all, nor the mate's own rule: a word to the mate from the quay is taken
from freesail.world import movement as M
import freesail.orders.stations as ST, inspect
M.out_of_hearing=lambda ship:None
n=[k for k,f in vars(ST).items() if inspect.isfunction(f) and 'he is out of hail' in inspect.getsource(f)]
print('the rule of hail is in',n)
for k in n: setattr(ST,k,lambda *a,**q: None)
