import re
t=open('/scratch/keep/mut395.py').read()
t=t.replace('for name, (a, b) in MUTS.items():\n    (M/F)','for name, (a, b) in [(k,v) for k,v in MUTS.items() if "awake" in k]:\n    (M/F)')
exec(compile(t,'mut395b','exec'))
