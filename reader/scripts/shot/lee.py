# what 7-148 asks, looked at: the engaging minutes, how near the wind her head came, whether the enemy lay to windward (she to leeward). lee.py <seed>
import sys,os; sys.path.insert(0,os.getcwd())
from freesail import units
from freesail.evolutions.scripts import close_hauled_true_angle
from freesail.world.geo import bearing_and_distance
from freesail.world.scenarios import begin, load_scenario, make_scenario_world
sf=load_scenario('data/scenarios/first-action.yaml'); w=make_scenario_world(sf,seed=int(sys.argv[1])); begin(w,sf); v=w.vessels.find('Renard'); c=units.rad_to_deg(close_hauled_true_angle(w.ship)); R=[]
for k in range(180):
    w.run(60)
    if w.captain.state=='engaging':
        h=units.rad_to_deg(float(w.ship.heading))%360; wd=units.rad_to_deg(float(w.wind.direction_from))%360; a=lambda x:abs((x-wd+180)%360-180)
        b=bearing_and_distance(w.position,v.position)[0]; b=b if abs(b)>7 or b==0 else b; R.append((a(h),a(b%360)))
    if v.struck: break
helm=[e.text for e in w.log if 'on the engaged beam' in e.text or 'wind' in e.text and str(e.actor).startswith('captain')]
print(os.path.basename(os.getcwd()),'seed',sys.argv[1],'close-hauled at',round(c),'engaging minutes',len(R),'nearest her head came to the wind',round(min(x for x,_ in R)),'| minutes within ten degrees of close-hauled',sum(x<c+10 for x,_ in R),'| minutes the enemy bore to windward (within 90 of the eye)',sum(y<90 for _,y in R),'nearest the eye',round(min(y for _,y in R)),'| helm orders for the beam',len(helm))
