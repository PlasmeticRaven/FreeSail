# the override file of Cartagena from the points taken off the sheet
import sys,math,json
import numpy as np
sys.argv=["x"]; sys.path.insert(0,"/scratch/p147"); sys.path.insert(0,"/home/user/wt-cart/tools")
import cartasound as Q, cartashore as H, build_charts as B
DOCK=[(649,2444,4),(739,2449,5),(816,2456,5),(947,2462,5),(709,2473,4.5),(773,2473,5.33),(853,2477,5.33),(914,2481,5.17),(977,2482,5),(1048,2483,5.17),(633,2500,6),(709,2535,4.83),(770,2523,5.5),(845,2528,5.17),(910,2533,5.17),(976,2531,5.5),(1044,2532,5.17),(1119,2529,5),(634,2549,5.5),(701,2592,5),(768,2577,5.33),(842,2577,5.17),(907,2579,5.17),(967,2580,5),(1041,2581,5.17),(1113,2588,4.67),(632,2618,4.5),(703,2626,4.33),(759,2624,5),(832,2627,5),(898,2630,5),(972,2625,4.83),(1036,2636,5.17),(652,2651,4),(628,2676,4.5),(700,2677,4.5),(753,2672,5),(834,2682,4.83),(899,2678,5.17),(958,2677,5),(1105,2665,5.17),(1028,2691,5.33),(661,2701,4),(627,2713,4.33),(700,2718,4.33),(752,2717,4.5),(793,2719,4),(864,2722,4),(950,2725,5),(1095,2745,3),(1085,2463,5),(1128,2461,5.83),(1150,2450,2.83),(1077,2392,2.83),(1076,2436,2.83),(1120,2364,4.67),(1126,2419,5)]
DOCKRING=[(1112,2757),(1095,2757),(1074,2755),(900,2742),(830,2738),(658,2727),(614,2722),(620,2620),(625,2540),(631,2430),(661,2432),(885,2446),(1067,2457)]
SHORE=H.W+H.E+DOCKRING
FRAME=[(2812,2061),(2788,1950),(2950,1750),(2900,1400),(2350,900),(1500,850),(850,900),(450,1500),(400,2500),(450,3000),(1000,3150),(1650,3050),(2150,2990),(2584,2931)]
if __name__=="__main__":
    pts=[(x,y,b) for x,y,b in Q.S]+DOCK
    keep=[]
    for x,y,b in pts:
        near=[k for k in keep if math.hypot(k[0]-x,k[1]-y)<11]
        if near:
            if abs(near[0][2]-b)>.2: print("read twice, differently:",(round(x),round(y),b),near[0])
            continue
        keep.append((round(x),round(y),b))
    S=np.array([H.ll(*q) for q in SHORE]); F=np.array([H.ll(*q) for q in FRAME])
    ins=[];out=[]
    for x,y,b in keep:
        la,lo=H.ll(x,y); (ins if B.point_in_polygon(np.array([la]),np.array([lo]),S)[0,0] else out).append((la,lo,b,x,y))
    print(len(pts),"read,",len(keep),"kept,",len(ins),"within the shore,",len(out),"without"); print([ (o[3],o[4],o[2]) for o in out])
    json.dump({"shore":S.tolist(),"frame":F.tolist(),"in":ins,"out":out},open("carta/points.json","w"))
