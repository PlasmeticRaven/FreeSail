import sys,os,re; sys.path[:0]=["/home/user/wt-dart/tools","/home/user/wt-dart"]
src=open("/scratch/p147/dart/lead.py").read().split("K=osgb(")[0]; exec(src)
import numpy as np, dem_reader as D
m=D.DemMosaic.read([Path("/scratch/dem-cache/Copernicus_DSM_COG_10_N50_00_W004_00_DEM.tif")])
g=lambda p: float(np.asarray(m.at(np.array([p.lat_deg*3600.]),np.array([p.lon_deg*3600.]))).ravel()[0])
for n,e,no in (("Dartmouth Castle, listed",288670,50332),("Dartmouth Castle, scheduled",288648,50276),("Kingswear Castle",289100,50270),("the Boat Float by its street, about",287830,51380),("Bayard's Cove, about",287930,50960)):
    p=osgb(e,no); near=[]
    for i in range(-6,7):
        for j in range(-6,7):
            q=P(p.lat_deg+i*.5/3600,p.lon_deg+j*.5/3600); near.append((round(g(q),1),round(q.lat_deg,5),round(q.lon_deg,5)))
    print(f"{n:36s} {p.lat_deg:.5f} {p.lon_deg:.5f} model {g(p):5.1f}; highest within 90 m {max(near)}")
