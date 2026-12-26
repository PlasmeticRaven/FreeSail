# package 70's engaging helm: the beam law alone, through the wind's eye if it leads there
from freesail.world import captains as C
def helm_in_action(heading_deg,wind_from_deg,closest_deg,bearing_deg,side,ratio,gage='weather'):
    sign=1.0 if side=='starboard' else -1.0
    return (bearing_deg-sign*max(35.0,min(125.0,90.0+55.0*(1.0-ratio))))%360.0,''
C.helm_in_action=helm_in_action
