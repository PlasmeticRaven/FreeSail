"""The groundings of the 49 days as sailed on the cure (w1): the charted dangers about each place, and what each rule says.
The places are to a tenth of a minute, so a distance is good to some 90 m."""
import json,glob,re,sys,os,math; sys.path[:0]=[os.getcwd()]
from freesail import units
from freesail.world.geo import Position,bearing_and_distance
from freesail.world.chart import load_chart
from tests.test_chart import WHOLE
ch=load_chart(WHOLE); C=units.CABLE
def pos(s):
    a,b,c,d,e,f=re.match(r"(\d+) ([\d.]+) ([NS]) (\d+) ([\d.]+) ([EW])",s).groups()
    return Position((int(a)+float(b)/60)*(1 if c=="N" else -1),(int(d)+float(e)/60)*(1 if f=="E" else -1))
for p in sorted(glob.glob('/scratch/day/w1_*.json')):
    for n,g in (json.load(open(p)).get("aground") or {}).items():
        q=pos(g["at"]); near=sorted((round(bearing_and_distance(q,f.position)[1]),f.name,f.kind,float(f.extent_m),f.head_above_datum_m()) for f in ch.nearby(q,4000,("rock","ledge","drying","island")) if f.is_ground)
        near=near[:2]
        print(p.split('w1_')[1][:-5],"|",n,"| h",g["h"],"| depth",g["depth"],"| off",g["off"],"|",near)
