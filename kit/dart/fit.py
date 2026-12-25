import numpy as np, math
# pixels of leaf 61 at full size; leaf 62 laid on by the letter T and the sounding 6, seen on both
c1=lambda x,y:(4182+x*3.0207,5355+y*3.0207)
v2=lambda x,y:(x*8.712+8343,y*8.712-17)
CP=[("Dartmouth Castle's point",c1(425,690),(50.3416,-3.5650)),
    ("the head of Warfleet cove",c1(362,385),(50.3430,-3.5735)),
    ("Kingswear Point",c1(735,465),(50.3479,-3.5738)),
    ("the creek's mouth, south side",c1(915,460),(50.3503,-3.5712)),
    ("the point south of Old Mill Bay",v2(20,690),(50.3604,-3.5796)),
    ("the head of the eastern bight by Hoodown",c1(1000,590),(50.3524,-3.5706)),
    ]
lat0,lon0=50.348,-3.572
xy=lambda la,lo:((lo-lon0)*111320*math.cos(math.radians(lat0)),(la-lat0)*111200)
def fit(cps):
    P=np.array([complex(*p) for _,p,_ in cps]).conj()   # y of a page runs down
    Q=np.array([complex(*xy(*g)) for *_,g in cps])
    A=np.c_[P,np.ones(len(P))]; s,_,_,_=np.linalg.lstsq(A,Q,rcond=None); return s
if __name__=="__main__":
    s=fit(CP); print("metres a pixel %.4f, turned %.1f deg"%(abs(s[0]),math.degrees(np.angle(s[0]))),"; the sheet's own mile (2,440 px) would be",round(2440*abs(s[0])),"m")
    for n,p,g in CP:
        q=s[0]*complex(*p).conjugate()+s[1]; r=q-complex(*xy(*g)); print(f"  {n:42s} off {abs(r):4.0f} m ({r.real:.0f} east, {r.imag:.0f} north)")
    S=[("8",c1(130,905)),("7",c1(232,873)),("13",c1(425,750)),("12",c1(597,540)),("12",c1(657,397)),("15",c1(795,300)),("20",c1(912,305)),("10",c1(955,397)),("7 anchor",c1(1030,355)),("3",c1(1045,445)),("Key",c1(1110,215)),("1",c1(1183,265)),("2",c1(1181,307)),("3",c1(1183,380)),("2",c1(1182,447)),("1",c1(1178,496)),("5",c1(1285,383)),("6",c1(1405,370)),("8",v2(65,733)),("8",v2(182,709)),("7",v2(242,712)),("7",v2(322,719)),("8",v2(402,715)),("9",v2(452,686)),("10",v2(492,650)),("12",v2(532,604)),("10",v2(545,568)),("7",v2(578,541)),("Kingswear Castle",c1(380,985)),("Dartmouth Castle tower",c1(410,650)),("Old Ruins",c1(505,845)),("the rock",c1(540,425))]
    for n,p in S:
        q=s[0]*complex(*p).conjugate()+s[1]; print(f"  {n:22s} {lat0+q.imag/111200:.4f} {-(lon0+q.real/(111320*math.cos(math.radians(lat0)))):.4f}")
