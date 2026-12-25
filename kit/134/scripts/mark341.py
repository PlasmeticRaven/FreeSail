import sys, os; sys.path[:0]=[os.getcwd()]
from freesail.world.chart import load_chart
from freesail.world.geo import Position, bearing_and_distance as bd, destination
import freesail.world.ports as PO, math
c=load_chart("channel-west"); p=PO.load_port(PO.port_files()["falmouth"], c)
rock=c.find_feature("the Black Rock"); O=p.outer_road.position; A=p.anchorage.position
print("rock",rock.position,rock.extent_m,"road",O,"anch",A)
def off(a,b):
    best=9e9
    for i in range(401):
        t=i/400; q=Position(a.lat_deg+(b.lat_deg-a.lat_deg)*t, a.lon_deg+(b.lon_deg-a.lon_deg)*t); best=min(best,bd(q,rock.position)[1])
    return round(best)
for name,m in (("50.1424 N 5.0250 W",Position(50.1424,-5.0250)),("50 08.5 N 5 01.5 W",Position(50+8.5/60,-(5+1.5/60)))):
    print(name,"road-mark",off(O,m),"mark-anchorage",off(m,A),"road to mark nm",round(bd(O,m)[1]/1852,2),"mark to anch",round(bd(m,A)[1]/1852,2))
    brg=bd(m,O)[0]
    for r in (0.2,0.4):
        q=destination(m,brg,r*1852); print("  turned",r,"mile short:",off(q,A),"m off the rock")
print("straight",off(O,A))
