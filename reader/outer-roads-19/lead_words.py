# the lead's ground words on a grid (300 m) four miles about each place, on one tree: run on two and compare
import sys,os,json; sys.path.insert(0,os.getcwd())
from freesail.world.chart import load_chart; from freesail.world.reckoning import ground_words
from freesail.world.geo import Position as Q
c=load_chart('atlantic-east'); P={'st-marys':(49.902,-6.327),'morlaix':(48.7,-3.88),'st-helier':(49.15,-2.14),'tangier':(35.8,-5.79),'malaga':(36.7,-4.395),'almeria':(36.81,-2.475),'cartagena':(37.58,-.984),'oran':(35.74,-.67),'ivica':(38.895,1.465),'palma':(39.53,2.63),'algiers':(36.79,3.13),'syracuse':(37.05,15.31),'trapani':(38.002,12.488),'la-rochelle':(46.157,-1.153),'lorient':(47.7348,-3.3509),'dartmouth':(50.3503,-3.5744),'st-malo':(48.6453,-2.0436)}
o={}
for k,(a,b) in P.items():
    q=Q(a,b)
    for i in range(-26,27):
        for j in range(-26,27):
            p=q.advanced(i*300.,j*300.); d=c.depth_at(p)
            if d is not None and d>0.5: o[f'{k},{i},{j}']=(ground_words(c,p,d),round(d,1),c.bottom_near(p))
json.dump(o,open(sys.argv[1],'w')); print(len(o))
