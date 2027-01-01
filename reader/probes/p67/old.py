"""V66: make DIR on the parent / open DIR on the hash: a squadron's game in fog and in a stated current, saved with the player in another ship; played an hour on."""
import sys; mode,D=sys.argv[1:3]; sys.argv=sys.argv[:1]; exec(open(__file__.replace("old.py","logs.py")).read().split('if __name__')[0])
D=Path(D); D.mkdir(exist_ok=True)
def line(w): return f"own {w.own.ship.name} at {w.position.lat_deg:.4f} {w.position.lon_deg:.4f} plane {tuple(round(x) for x in w.weather_plane(w.position))} sky {w.conditions.weather} {w.conditions.visibility} sunset {w.sun_times().sunset:%H:%M:%S}"
if mode=="make":
    for k,extra in (("fog",'weather: {climatology: true, sky: {weather: fog, visibility: a cable}}'),("set",'current: {knots: 3, toward_deg: 90}')):
        w=make(11,"1805-11-12T10:00",extra) if k=="set" else None
        if w is None:
            src=open(__file__.replace("old.py","logs.py")).read().split('if __name__')[0].replace("weather: {{climatology: true}}","weather: {{climatology: true, sky: {{sky: overcast, weather: fog, visibility: a cable}}}}"); ns={"__file__":__file__.replace("old.py","logs.py")}; exec(src,ns); w=ns["make"](11,"1805-11-12T10:00")
        w.run(1800); w.follow("Nimble"); w.run(1200); print(k,line(w)); replay.save_to_file(w,D/f"{k}.json"); w.run(1800); print("   played on",line(w))
else:
    for k in ("fog","set"):
        j=D/"j"; j.mkdir(exist_ok=True); shutil.copy(D/f"{k}.json",j)
        for p in (D/f"{k}.json",j/f"{k}.json"):
            w,r=replay.load_report(p,ship_factory); print(k,r.how,line(w),[x[:150] for x in r.words]); t=w.clock.tick; w.run(1800); print("   on",line(w),[x for h in w.hulls.values() for x in wx(h,t)][:4]); w.follow("Amazon"); w.run(120); print("   home",line(w),[x for h in w.hulls.values() for x in wx(h,t)][:4],flush=True)
