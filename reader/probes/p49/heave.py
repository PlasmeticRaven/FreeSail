import sys, math
from pathlib import Path
sys.path[:0]=["tests","."]
src=open("/tmp/probes/p49/bar.py").read().split("JS=")[0]
exec(src)
JS="""([sea,sp]) => { const G=ShipGL, sw=G.seawayOf(sea,0,sp); let c=0,p=0,m=0; for(let i=0;i<12000;i++){const h=G.seawayAt(sw,sea.tick+i/10).heave; if(p*h<0)c++; p=h; m=Math.max(m,Math.abs(h));} const st=G.stateAt(sw,sea.tick); return [2400/c,m,Math.min(...st.waves.filter(w=>w.a>0.0005).map(w=>6.283/w.k)),Math.max(...st.waves.filter(w=>w.a>0.0005).map(w=>6.283/w.k))]; }"""
with sync_playwright() as p:
    b=p.chromium.launch(headless=True,executable_path=T.chromium_path()); x=b.new_page(); x.set_content("<canvas></canvas>")
    for f in ("units.js","projection.js","shipview.js","shipgl.js"): x.add_script_tag(path="client/"+f)
    for ship in ("frigate-36","cutter"):
        P=part(ship)
        for name,h,w,df,ds,sp in SEAS:
            th,tw=4*math.sqrt(h),6*math.sqrt(w); frm,sf=math.radians(df),math.radians(ds)
            r=N(sea_m=h,sea_from_rad=frm,swell_m=w,swell_period_s=tw,swell_from_rad=sf); roll,_p,heave=Motion(P).targets(N(reading=lambda r=r:r,sea_period_s=th),0.0)
            sea=dict(SeaCarry(1805).at(200000,dict(sea_m=h,sea_from=frm,sea_period_s=th,swell_m=w,swell_from=sf,swell_period_s=tw,roll_deg=roll,heave_m=heave,roll_period_s=P.roll_period_s),(sp,0.0))); sea["length_m"]=P.length_m
            g=x.evaluate(JS,[sea,sp]); print(f"{ship} ({P.length_m} m) {name:34} heave every {g[0]:4.1f} s, {g[1]:.2f} m most; waves {g[2]:.1f} to {g[3]:.0f} m long")
    b.close()
