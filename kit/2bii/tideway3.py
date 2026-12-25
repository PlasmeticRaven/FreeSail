import sys,os,math,gzip,json,glob
root=sys.argv[1]; sys.path[:0]=[root]; os.chdir(root)
from freesail.world.chart import load_chart
from freesail.world.geo import Position,destination,bearing_and_distance
ch=load_chart("channel-west")
p=Position(50.15323,-5.02667)
for b in range(-20,60,5):
    row=[]
    for d in range(50,1000,50):
        q=destination(p,(346.8+b)%360,d); z=ch.depth_at(q); row.append(None if z is None else round(z,1))
    print(b,row)
