"""374: outer roads near which a captain counts his road reached (1.5 nm) in water too deep for a cable. python3 deep21.py ROOT"""
import sys,os; root=sys.argv[1]; sys.path.insert(0,root); os.chdir(root)
from freesail.world.chart import load_chart; from freesail.world.ports import load_port,port_files
from freesail.world.geo import destination as dp
c=load_chart("atlantic-east"); FM=1.8288; rows=[]
for k,p in port_files().items():
    q=load_port(p,c); o=q.outer_road; at=(c.depth_at(o.position) or 0)/FM
    ring=[(c.depth_at(dp(o.position,b,1.5*1852)) or 0)/FM for b in range(0,360,15)]
    rows.append((k,o.feature_id or "(no mark)",o.name,at,max(ring),sum(x>80 for x in ring),sum(x>40 for x in ring),o.position))
rows.sort(key=lambda r:-r[4])
print("| port | the mark | fathoms at the mark | deepest at 1.5 miles | of 24 bearings, over 80 fathoms | over 40 |"); print("|---|---|---|---|---|---|")
for r in rows:
    if r[4]>40: print(f"| {r[0]} | {r[1]} | {r[3]:.0f} | {r[4]:.0f} | {r[5]} | {r[6]} |")
print("over 80:",sum(r[5]>0 for r in rows),"over 40:",sum(r[6]>0 for r in rows))
