"""The page the lead asked for: each road whose water is less than its figure, and the nearest place with its pilot's own depth and a clear swing."""
import sys,os,math; sys.argv=["x"]; sys.path.insert(0,"/tmp/claude-0/s/090418368502/scratchpad/p147/f359")
from list59 import L,c,FM
from freesail.world.geo import bearing_and_distance as bd, destination as dp
B=.914; R=.888
# the pilot's words, in English fathoms (None: no depth given, the figure is a judgement)
W=dict(alderney=(5,10),almeria=(10*B,15*B),angra=(30*B,40*B),augusta=(8,11),bizerta=(9*B,10*B),bona=(15*R,16*R),boulogne=None,cabras=None,cagliari=(6,8),calais=None,carloforte=(6,7),ceuta=(8*B,14*B),collo=(14*R,15*R),djidjelli=(10*R,12*R),dover=None,downs=None,dunkirk=(6,8),falmouth=(7,17),gaeta=(10,12),genoa=None,gibraltar=None,girgenti=(7,10),horta=(35*B,40*B),ivica=(7*B,8*B),leghorn=(5.5,7),licata=(7,12),lisbon=(15*B,18*B),maddalena=None,marsaxlokk=(5,15),mgarr=(10,10),morlaix=(6,7),naples=(30,35),oran=(16*B,20*B),paimboeuf=(7,8),palma=(6.5*B,10*B),poole=(10/6,40/6),reggio=(10,20),rochefort=(7,8),rosas=(7*B,9*B),santander=(4*B,6*B),scilla=None,stora=(9*R,10*R),syracuse=(5,9),tabarka=(9*B,10*B),tangier=(10*B,13*B),tarifa=(16*B,20*B),terranova=(7,11),trapani=(8,10))
W.update({"civita-vecchia":(16/6,3),"la-goletta":(5,6),"la-rochelle":(5,8),"lagos":(16*B,20*B),"las-palmas":None,"le-havre":(3,4),"le-palais":(8,15),"porto-farina":(5*B,6*B),"san-fiorenzo":(9,10),"san-sebastian-de-la-gomera":(7,15),"st-pauls-bay":(6,10),"st-peter-port":(9,16)})
CARD="N NNE NE ENE E ESE SE SSE S SSW SW WSW W WNW NW NNW".split()
def ringmin(p,Rm,stop):
    m=99.0; r=25
    while r<=Rm:
        n=max(8,int(2*math.pi*r/25))
        for k in range(n):
            d=c.depth_at(dp(p,360*k/n,r)); d=99 if d is None else d
            if d<m: m=d
            if m<stop: return m
        r+=25
    return m
for k,i,fig,w,f in L:
    p=c.features[i].position; rg=W[k]; lo,hi=rg if rg else (fig*.9,fig*1.1)
    near=None; swing=None; stop=min(6.0,.6*lo*FM)
    if lo*.97<=w<=hi*1.03: near=(0,0,w,p)
    for r in range(0,5000,40):
        n=max(1,int(2*math.pi*r/60))
        for q0 in range(n):
            q=dp(p,360*q0/n,r) if r else p; d=c.depth_at(q)
            if d is None or not lo*.97*FM<=d<=hi*1.03*FM: continue
            if near is None: near=(r,360*q0/n,d/FM,q)
            m=ringmin(q,150,stop)
            if m>=stop: swing=(r,360*q0/n,d/FM,m,q); break
        if swing: break
    s=lambda t: f"{t[0]} m {CARD[int(t[1]/22.5+.5)%16]} {t[2]:.1f} fm" if t else "none in 5 km"
    print(f"{k}|{i}|{fig:.1f}|{w:.1f}|{f'{lo:.1f}-{hi:.1f}' if rg else 'judged'}|nearest {s(near)}|with 150 m clear {s(swing)}"+(f" least {swing[3]:.1f} m at {swing[4].lat_deg:.4f} {swing[4].lon_deg:.4f} level {c.level_at(swing[4])}" if swing else "")+f"|now least within 150 m {ringmin(p,150,-99):.1f}",flush=True)
print("DONE")
