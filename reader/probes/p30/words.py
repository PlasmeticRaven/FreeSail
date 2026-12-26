import sys; sys.path.insert(0,'.')
from freesail.ui.painter import _about
for of,kw in ((1,{}),(2,{'shown':1}),(3,{'shown':1}),(5,{'shown':1})):
    for k in ('behind','against','hidden','land','far'):
        n=of-kw.get('shown',0); f={'of':of,'shown':0,k:n}|kw; print(k,n,'|',_about(f,True,of))
