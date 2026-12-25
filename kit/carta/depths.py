import sys,os,json; root=sys.argv[1]; sys.path.insert(0,root); os.chdir(root)
from freesail.world.chart import load_chart
from freesail.core.world import Position
c=load_chart("mediterranean-west") if len(sys.argv)<3 else load_chart(sys.argv[2])
P=[("the outer road",37.5800,-0.9840),("off the Podadera",37.5822,-0.9860),("the mouth's middle",37.5846,-0.9818),("the wall, west",37.5872,-0.9848),("the wall, middle",37.5872,-0.9810),("the wall, east",37.5872,-0.9770),("between Navidad's point and the Laxa",37.5876,-0.9845),("the Laxa",37.58914,-0.98342),("the Laxa of Santa Ana",37.58241,-0.97961),("the old road for all",37.5910,-0.9852),("the Bay's new road",37.59115,-0.97910),("the Espalmador, new",37.5881,-0.9868),("the harbour's middle",37.5935,-0.9800),("the modern inner quay",37.5945,-0.9820),("off the mole",37.5972,-0.9849),("the landing, new",37.5979,-0.9852),("the landing, old",37.6000,-0.9860),("the arsenal's dock",37.5975,-0.9880)]
r=[(n,round(float(c.depth_at(Position(a,b))),1)) for n,a,b in P]
def along(a,b):
    d,*rest=c.least_depth_along(Position(*a),Position(*b)); return round(float(d),1)
W=[("outer road to the Bay",(37.5800,-0.9840),(37.59115,-0.97910)),("outer road to the Espalmador by 37.5872/-0.9846",(37.5800,-0.9840),(37.5872,-0.9846)),("...thence",(37.5872,-0.9846),(37.5881,-0.9868)),("the narrows, side to side",(37.58535,-0.98500),(37.58395,-0.97885))]
print(json.dumps(r+[(n,along(a,b)) for n,a,b in W]))
