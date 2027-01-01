"""Every boat's file in a row: the patterns and the boats by rule."""
import glob, sys, os, yaml
def show(root):
    rows=[]
    for p in sorted(glob.glob(root+"/data/ships/boat-*.yaml")):
        d=yaml.safe_load(open(p,encoding="utf-8")); h=d["hull"]; c=d.get("crew",{}); o=d.get("oars",{})
        L=h["length_waterline_m"]/.3048
        rows.append((L,os.path.basename(p)[5:-5],h.get("beam_m"),h.get("draught_m"),h.get("deck_height_m"),h["displacement_kg"],o,c.get("complement"),d["spars"][0]["height_m"],d["sails"][0]["area_m2"],h["hull_speed_kn"]))
    for r in sorted(rows): print("%5.1fft %-14s beam %s dr %s side %s kg %s oars %s crew %s mast %s lug %s hs %s"%r)
show(sys.argv[1])
print("\nships' lists")
for p in sorted(glob.glob(sys.argv[1]+"/data/ships/*.yaml")):
    b=os.path.basename(p)[:-5]
    if b.startswith("boat-"): continue
    d=yaml.safe_load(open(p,encoding="utf-8"))
    print(b,d["crew"]["complement"],"|",";  ".join(f"{x['name']} {x['kind']} {x['length_ft']}ft o{x['oars']} c{x['crew']} {x['tons']}t {str(x.get('file','-')).split('/')[-1][5:-5]}" for x in d["boats"]))
