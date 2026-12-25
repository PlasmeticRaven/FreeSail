import sys,os,math; root=sys.argv[1]; sys.path.insert(0,root); os.chdir(root)
from freesail.world.chart import load_chart
from freesail.world.geo import destination as dp
from freesail.core.world import Position
for reg in ("channel-mid","channel-west","atlantic-east"):
    c=load_chart(reg); p=Position(50.3503,-3.5744)
    print(reg,"at the mark %.1f"%c.depth_at(p),"| least on each circle:",{r:round(min(c.depth_at(dp(p,b,r)) or 0 for b in range(0,360,3)),1) for r in (50,75,100,125,150,175,185,200,225,250)})
