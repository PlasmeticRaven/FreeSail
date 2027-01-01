"""V47: the guns' named roll and the page's wait. `rolls.py HASH_ROOT TRUNK_ROOT`. Of 400 rounds in each sea: found, the wait, and, for each found, which way the gun's side is going at the moment drawn and the top of that swing."""
import sys, math
from pathlib import Path
sys.path[:0]=["tests","."]
from playwright.sync_api import sync_playwright
import test_harbour as T
from freesail.api.viewer_sea import SeaCarry
roots=dict(zip(("hash","trunk"),map(Path,sys.argv[1:3])))
JS="""([sea,sp]) => { const G=window.ShipGL, sw=G.seawayOf(sea,0,sp), T=sea.motion.roll_period_s, R=180/Math.PI; let none=0,w=0,far=0,wrong=0,small=0,early=0,off=0;
 for(let i=0;i<400;i++){ const t=sea.tick+i*2.7, side=i%2?1:-1, which=i%4<2?'down':'up', g=which==='up'?-1:1, r=G.nextRoll(sw,t,side,which); if(r===null){none++;continue;}
  if(r<t) early++; w+=r-t; far=Math.max(far,r-t); const a=u=>side*g*G.seawayAt(sw,u).roll*R; off=Math.max(off,Math.abs(a(r))); if(!(a(r+.1)>a(r-.1))) wrong++; let top=0; for(let u=r;u<r+T/2;u+=.05){const v=a(u); if(v<-.0001&&u>r+.1)break; top=Math.max(top,v);} if(top<.3*sea.motion.roll_deg/1.27*.98) small++; }
 return {none,mean:+(w/(400-none)).toFixed(2),longest:+far.toFixed(1),before:early,goingWrongWay:wrong,smallSwing:small,degFromLevel:+off.toFixed(3)}; }"""
with sync_playwright() as p:
    b=p.chromium.launch(headless=True,executable_path=T.chromium_path())
    for name,h,w,roll,own,th,tw in (("frigate, calm",.011,.272,.65,8.24,.42,3.13),("frigate, 1 m",1,0,2.74,8.24,4,0),("frigate, 1.5 + swell",1.5,1.2,5.1,8.24,4.9,6.6),("frigate, gale",5,2,23,8.24,8.9,8.5),("frigate, 12 s swell",.3,4,6.8,8.24,2.2,12),("cutter, 1 m",1,0,18,4.44,4,0),("cutter, gale",5,2,11.7,4.44,8.9,8.5)):
        for k,root in roots.items():
            x=b.new_page(); x.set_content("<canvas></canvas>")
            for f in ("units.js","projection.js","shipview.js","shipgl.js"): x.add_script_tag(path=str(root/"client"/f))
            sea=dict(SeaCarry(1805).at(200000,dict(sea_m=h,sea_from=1.57,sea_period_s=th,swell_m=w,swell_from=1.9,swell_period_s=tw,roll_deg=roll,heave_m=.3,roll_period_s=own),(2.,0.0))); sea["length_m"]=41.8 if own>8 else 15.2; sea["roll_doctrine"]="down"
            print(f"{name:22} {k:5}",x.evaluate(JS,[sea,2.0]),flush=True); x.close()
    b.close()
