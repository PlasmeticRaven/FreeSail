import json,sys,math
sys.path.insert(0,"/scratch/p147"); import cartafit as F
d=json.load(open("carta/points.json"))
use=[n for n in F.C if n not in("catedral antigua","San Diego")]; p=F.fit(use)
def res(n):
    x,y,la,lo=F.C[n]; a=F.to(p,x,y); e,nn=F.en(la,lo); return math.hypot(a[2]-e,a[3]-nn)
head='''# Cartagena, the harbour and the arsenal's dock, as Tofiño drew them (carried fault 99).
# Read by hand off a scan by one reader; the points are places on the sheet, not a tracing of the image.
#
# What was wrong. The modern port's two breakwaters, joined by the grid into one wall, shut the
# harbour's mouth to every keel, and its quays and docks stand where the harbour lay: of 322 soundings of the sheet's
# within the harbour, 155 fell on the grid's land. The grid's cells there are EMODnet's, a hundred
# metres wide, and its west and east shores stood 150 to 250 m from the sheet's.
#
# The sheet. Vicente Tofiño de San Miguel, "Plano de la Ciudad, Puerto, y Arsenal de Cartagena", 1788:
# the shore, the dock, the forts, both sunken rocks and some 350 soundings laid by angles, a scale of
# a thousand Castilian varas. "Los numeros de la Sonda son brazas de a 6 pies de Castilla." The scan is
# the Real Academia de la Historia's (Biblioteca Digital, registro 29082, signatura C-060-036), under the
# Public Domain Mark 1.0; the terms in docs/references/licences/scans-read.md.
#
# The fit. A similarity by least squares on eleven places that stand today (Wikidata's coordinates,
# CC0): the scale 1.054 m a pixel (the engraved bar gives 1.052), the sheet turned 71.2 degrees. The
# points lie 17 to 56 m off, those at the mouth 17 to 25. Two more were tried and left out, the old
# cathedral (120 m) and San Diego (79 m), inside the city.
#
# The check on it. Tofiño 1787, 'Ciudad de Cartagena y su Puerto', p. 77: the narrows between the fort of the
# Navidad and the battery of Santa Florentina 325 toesas, which is 633 m; the fitted sheet has 630.
# Seaward of the mouth, where nothing has been built, twelve of his fourteen soundings lie within 4 m of
# the grid's, in 13 to 34 m; the two that do not stand close under the castle of Santa Ana.
#
# What is not taken. The dry docks and slips of the arsenal, and the foul ground he marks with crosses
# close under the shore: each cell has the sounding nearest to it, no rock between.

region: mediterranean-west
name: cartagena
sheet: "Tofiño 1788, 'Plano de la Ciudad, Puerto, y Arsenal de Cartagena' (Real Academia de la Historia, registro 29082)"
source: "Tofiño 1788, the plan of Cartagena, its soundings, its shore and its dock; Tofiño 1787, 'Ciudad de Cartagena y su Puerto', pp. 76 to 90"
units: brazas
datum: "the sheet states none, in a sea with next to no tide; read as low water of springs, JUDGEMENT"
# The nearest gauge is Almería's: the mean level 0.29 m over the lowest astronomical tide, springs
# ranging 0.27 m (data/tides/constituents.yaml), so low water of springs stands 0.15 m over the datum
# there. The tide dies away to the east; 0.2 m is taken here.
datum_above_chart_datum_m: 0.2
datum_above_sure: JUDGEMENT   # how sure the height above is (package 147, step 4; tools/build_charts.py DATUM_SURE)
control_points:
'''
L=[head]
EN={"castillo de Galeras":"the castle of Galeras","castillo de los Moros":"the castle of the Moors","castillo de la Concepción":"the castle of the Concepción","Hospital Real":"the royal hospital","Santa María de Gracia":"the church of Santa María de Gracia","Santa Florentina":"the battery of Santa Florentina","Santa Ana":"the castle of Santa Ana","Trincabotijas baja":"the battery of Trincabotijas","Navidad":"the fort of the Navidad","Podadera":"the fort of the Podadera","Escombreras isle":"the isle of Escombreras"}
for n in use:
    x,y,la,lo=F.C[n]; L.append('  - {name: "%s", sheet_px: [%d, %d], lat_deg: %.5f, lon_deg: %.5f, residual_m: %d, source: "Wikidata"}\n'%(EN[n],x,y,la,lo,round(res(n))))
L.append('''# The harbour whole (tools/build_charts.py, `load_sounded`). `shore` runs along the sheet's low-water
# line from the arsenal's corner by the city, Santa Lucía and the east side to the castle of Santa Ana, over the mouth
# to the Podadera, and by the Navidad and the Espalmador grande round the dock. `soundings`: [lat, lon, brazas].
sounded:
  - id: cartagena-harbour
    name: "the harbour of Cartagena, the mouth to the city, and the arsenal's dock"
''')
def rows(k,v,per):
    L.append("    %s:\n"%k)
    if per==1: L.extend("      - %s\n"%r for r in v)
f=lambda q:"[%.5f, %.5f]"%(q[0],q[1])
L.append("    shore: ["+",\n      ".join(", ".join(f(q) for q in d["shore"][i:i+4]) for i in range(0,len(d["shore"]),4))+"]\n")
L.append("    frame: ["+",\n      ".join(", ".join(f(q) for q in d["frame"][i:i+4]) for i in range(0,len(d["frame"]),4))+"]\n")
s=["[%.5f, %.5f, %s]"%(a,b,("%.2f"%c).rstrip("0").rstrip(".")) for a,b,c,_,_ in d["in"]]
L.append("    soundings: ["+",\n      ".join(", ".join(s[i:i+3]) for i in range(0,len(s),3))+"]\n")
import os
out="/home/user/wt-cart/data/charts/overrides/mediterranean-west"; os.makedirs(out,exist_ok=True)
open(out+"/cartagena.yaml","w",encoding="utf-8").write("".join(L))
