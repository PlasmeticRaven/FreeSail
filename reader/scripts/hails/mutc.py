import os
from freesail.world import signalling as SG
_o=SG.one_company; m=os.environ.get('MUT')
if m=='all': SG.one_company=lambda *a,**k: True
if m=='none': SG.one_company=lambda *a,**k: False
