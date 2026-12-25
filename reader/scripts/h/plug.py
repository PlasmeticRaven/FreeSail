import os
k=os.environ['PLANT']
from freesail.world import dealings as D, movement as M
import freesail.orders as O
if k=='prompt': D.Dealings._voice_elsewhere=lambda s,p: False
if k=='book': M.visitor_at_prompt=lambda ship: None
if k=='one':
    pass
if k=='load': M.in_no_boat_at_load=lambda w: []
