# dng50.py: every port's road, sixteen winds: does the tack she takes for "the more water" cross a charted danger that the soundings do not show, and does the account matter
import sys,os,math; S='SCRATCH'; os.chdir(S+'/b1'); sys.path.insert(0,os.getcwd())
from types import SimpleNamespace as N
from freesail import units
from freesail.world.chart import load_chart; from freesail.world.ports import load_port,port_files
from freesail.world.geo import destination
import freesail.evolutions.scripts as SC
ch=load_chart('atlantic-east'); D=4.6; n=bad=0; by=math.radians(67.5+5.6)
for pid in sorted(port_files()):
    try: at=load_port(port_files()[pid],ch).anchorage.position
    except Exception: continue
    w=N(chart=ch,position=at,ship=N(hull=N(spec=N(draught_m=D))),tide_height_m=0.0)
    for k in range(16):
        wind=math.radians(22.5*k); r={t:SC._clear_run_nm(w,wind-s*by) for t,s in SC.CASTS}; t=max(r,key=lambda x:(r[x],x=='starboard')); n+=1
        def first(t):
            s=dict(SC.CASTS)[t]; h=math.degrees(wind-s*by)%360; to=destination(at,h,max(r[t],.1)*1852); out=[]
            for f,off,along in ch.line_passes(at,to,units.CABLE):
                hd=ch.feature(f.id).head_above_datum_m()
                if f.is_hazard and off<=max(f.extent_m,30) and (hd is None or hd>-D): out.append((f.id,round(off),round(f.extent_m)))
            return out
        a=first(t); o='larboard' if t=='starboard' else 'starboard'
        if a: bad+=1; print(pid,'wind',22.5*k,'takes',t,{x:round(y,1) for x,y in r.items()},'over',a[:2],'| the other tack crosses',first(o)[:1])
print('cases',n,'her tack crosses a charted danger within the water she counts',bad)
