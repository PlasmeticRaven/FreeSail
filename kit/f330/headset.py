"""Writes `at`, `at_m` and the worked-out `dries_m` into the features files."""
import re,sys,glob,os; sys.path[:0]=[".","tools"]
import chart_heads as H, yaml
from freesail.world.tide import load_tide
from freesail.world.geo import Position
FT,FM,BR=0.3048,1.8288,1.67181
LW,HT,HW,NE="low water","half tide","high water","low water of neaps"
T={ # id: (at, at_m, the words)
"rose-rock":(LW,-13*FT,"'13 feet at low water'"),"spanam-rock":(LW,-4.5*FM,"4 1/2 fathoms"),"craggan-rock":(LW,-9.5*FT,"'9 1/2 feet at low water'"),
"the-manacles":(HT,0,"'the rest cover and uncover': JUDGEMENT, at half tide"),"penwin-and-vaze":(LW,0,"the Penwin 'awash at low water'"),"the-gedges":(LW,0,"'dry at low tides'"),
"black-rock-falmouth":(HT,0,"'appears at half-tide'"),"governor-rock":(LW,-2*FM,"'a 2-fathom patch'"),"the-old-wall":(LW,-27*FT,"27 feet"),
"udder-rock":(LW,3*FT,"'at low spring tides appears 3 feet above the surface'"),"dragstone":(LW,-11*FT,"'not more than 11 feet ... at low water'"),"the-knap":(LW,-18*FT,"18 feet by White, 20 by Imray"),
"low-lee":(LW,-4*FT,"'but 4 feet water on it at low spring tides'"),"runnel-stone":("4 hours' ebb",0,"'shows at about 4 hours' ebb'"),"seven-stones":(HT,0,"the Pollard 'appears at half ebb'"),
"the-gilstone":(LW,0,"'appears at low water'"),"woolpack-rock":("5.5 hours' ebb",0,"'a little before low water'"),"spanish-ledge":(LW,-5*FT,"'but 5 feet ... at low water'"),"bartholomew-ledge":(LW,0,"'dries nearly at low water'"),
"old-wreck-rock":(LW,-3*FT,"3 feet"),"crow-rock":("5 hours' flood",0,"the Great Crow 'nearly awash at five hours flood'"),"les-platresses":(LW,-1,"'rocks under water': JUDGEMENT, a metre"),
"la-valbelle":(LW,-15*FT,"15 to 18 feet at low water springs, the least"),"la-vinotiere":(LW,-1,"'a rock under water': JUDGEMENT, a metre"),"buzec-rock":(LW,-3,"'very dangerous to large ships at low water': JUDGEMENT, three metres"),
"les-fillettes":(LW,0,"'never uncovered but at spring tides'"),"le-bellen":(LW,-1,"a rock to be avoided: JUDGEMENT, a metre under"),"gouemont-and-vandree":(LW,-12*FT,"12 or 13 feet at low water springs"),"la-plate":(LW,-1,"'under water': JUDGEMENT, a metre"),
"the-homestone":(LW,-4.5*FT,"Imray's shoalest spot, 4 1/2 feet; White's 3 feet is 'on some occasions'"),"portland-ledge":(LW,-3*FM,"3 to 9 fathoms, the least"),"pierre-au-vrach":(LW,0,"'appears only at low water spring tides'"),
"roustel":("4 hours' ebb",0,"'does not appear until four hours ebb' (White); 'never seen but at half ebb' (Faden)"),"les-trois-grunes":(LW,0,"'appearing at low water great spring tides'"),"pierre-de-rance":(LW,0,"'show at low water'"),
"bembridge-ledge":(LW,0,"the Cole 'uncovers at low water'"),"the-nab":(LW,-23*FT,"'only 23 feet over it at low tide'"),"the-owers":(LW,-4*FT,"4 to 24 feet, the least"),"the-owers-brake":(LW,-4*FT,"4 to 24 feet, the least"),
"bognor-rocks":(LW,0,"JUDGEMENT: dry at low water of springs"),"the-splinter":(LW,0,"'dry in many places at low water'"),"l-eclat":(LW,-7*FT,"'not above 7 or 8 feet in ordinary tides'"),
"the-amfar":(NE,0,"'dry every tide', and so at neaps"),"rocks-of-calvados":(LW,0,"'never uncovered but at spring tides'"),
"la-jument-glenan":(LW,0,"'almost perpetually under water'"),"basse-palais":(LW,-4.5*FM,"4 1/2 fathoms at low water"),"le-four-croisic":(NE,0,"'dry every tide', and so at neaps"),"les-morees":(HT,0,"'covered at half tide'"),
"les-baleines":(LW,-1,"'never uncovered': JUDGEMENT, a metre"),"laverdin":(LW,0,"'dries in spring tides'"),
"bancha-grande":(LW,-2.5*BR,"2 1/2 brazas at low water"),"bancha-san-sebastian":(LW,-3*BR,"3 to 3 1/2 brazas"),"santander-bank":(LW,0,"'partly dries at low water'"),"la-muela":(LW,-BR,"'one braza of water on it at low water'"),
"pedrido":(LW,0,"'some of its stones showing at low water'"),"baldayo-shoals":(LW,0,"'at low water up to seven stones show', the middle one at high"),"bufardo":(LW,-1,"no depth: JUDGEMENT, a metre, for it breaks with little sea"),"quebranta":(LW,0,"'a peak like a buoy that shows at low water'"),
"turdeiro":(LW,-2.5*BR,"2 1/2 brazas"),"meixidos":(LW,-.5*BR,"'only half a braza'"),"biduido":(LW,-3.5*BR,"3 1/2 brazas at low water"),"silleiro-reef":(LW,0,"'at low water part of it shows'"),
"cavalos-de-fao":(LW,0,"'level with the water'"),"estelas-laja":(LW,0,"'at low water is awash'"),"el-sabinal":(LW,0,"'uncovers at low water'"),"candor-reef":(LW,-7*.2786,"seven pies at low water, the least"),"rota-rocks":(LW,0,"'some of which show'"),
"la-olla":(LW,-BR,"'only a braza'"),"los-cochinos":(LW,0,"'show at low water'"),"las-puercas":(HW,0,"'very visible at low water and even at high'"),
"great-salvage-north-shoal":(LW,-3*FM,"JUDGEMENT: the eastern spots' three fathoms"),"great-salvage-ne-shoals":(LW,-3*FM,"JUDGEMENT: the eastern spots' three fathoms"),"great-salvage-east-shoals":(LW,-3*FM,"3 and 3 1/2 fathoms, the least"),"mazagan-ledge":(LW,0,"'uncovered at low water'"),
"the-regas":(LW,-1.7,"5 or 6 feet"),"the-veyrun":(LW,-15*FT,"15 feet"),"canoubier":(LW,-FT,"one foot"),"cassidaigne":(LW,-2.5*FT,"2 or 3 feet"),"ile-verte-shoal":(LW,-5*FT,"5 or 6 feet, the least"),"rascas":(LW,0,"'level with the water'"),
"esquillade":(LW,-.5,"'sunken rocks': JUDGEMENT, half a metre"),"palamos-rock":(LW,-11*.2786,"11 pies"),"lavezzi-rock":(LW,-8*.2786,"8 pies"),"citadel-rock":(LW,-1.25*FM,"1 1/4 fathoms"),
"paganetto-rocks":(LW,.6,"'just above water': JUDGEMENT, two feet"),"mezzo-passo-rocks":(LW,.6,"low rocks just out of the water: JUDGEMENT, two feet"),"parau-rocks":(LW,.9,"'about 3 feet above the sea'"),"the-monks-maddalena":(LW,3.0,"low rocks 'always above water': JUDGEMENT, ten feet"),
}
if __name__=="__main__":
    t=load_tide(); seen=set(); rows=[]
    for f in sorted(glob.glob("data/charts/features/*.yaml")):
        s=open(f,encoding="utf-8").read(); s0=s; d=yaml.safe_load(s); fs=d["features"] if isinstance(d,dict) else d
        for x in fs or []:
            if x["id"] not in T: continue
            at,m,words=T[x["id"]]; seen.add(x["id"]); m=round(m,2)
            new=round(H.level_m(t,Position(x["lat_deg"],x["lon_deg"]),at)+m,1)+0.0
            i=re.search(r"(?m)^( *)- id: "+re.escape(x["id"])+r" *$",s); a=i.start(); n=re.search(r"(?m)^ *- id: ",s[i.end():]); b=i.end()+n.start() if n else len(s); e=s[a:b]
            ind=re.search(r"(?m)^( +)kind:",e)[1]; old=x.get("dries_m")
            q='"%s"'%at if "'" in at else at
            block=f"{ind}dries_m: {new:g}  # {'%g'%old if old is not None else 'none, so nought,'} before; worked out from the next two lines (tools/chart_heads.py)\n{ind}at: {q}\n{ind}at_m: {m:g}  # {words}\n"
            if old is not None: e2,k=re.subn(r"(?m)^ *dries_m:.*\n",lambda _:block,e,count=1)
            else: e2,k=re.subn(r"(?m)^( *height_m:.*\n)",lambda z:z[1]+block,e,count=1)
            assert k==1,x["id"]; s=s[:a]+e2+s[b:]; rows.append((os.path.basename(f)[:-5],x["id"],old,new,at,m))
        if s!=s0: open(f,"w",encoding="utf-8").write(s); yaml.safe_load(s)
    print("not found",set(T)-seen,len(rows))
    for r in rows: print("%-14s %-26s %6s -> %5.1f  %-18s %+.2f"%(r[0],r[1],r[2],r[3],r[4],r[5]))
