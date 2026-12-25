import re,sys,glob,os; sys.path[:0]=[".","tools","/scratch/p147/f330"]
import chart_heads as H, yaml
from freesail.world.tide import load_tide
from freesail.world.geo import Position
LW,HT,HW="low water","half tide","high water"; J="JUDGEMENT"
T={"penmarch-rocks":(HW,0,None,"'above and under water'"),"bout-des-chats":(HT,0,0,f"'a bank of rocks', and no word of its height: {J}"),"les-truies":(HT,0,0,f"rocks to be passed by a mark, and no word of their height: {J}"),
"quiberon-ledge":(HT,0,0,f"'a ledge of rocks', and no word of its height: {J}"),"la-teignouse":(HW,3,None,f"'a high rock': {J}, three metres over high water"),"the-cardinals":(HW,4,None,f"'the largest above water': {J}, four metres"),
"pierre-percee":(HW,3,None,f"a rock passed close by: {J}, three metres over high water"),"chiens-perrins":(HT,0,0,f"'a multitude of rocks', and no word of their height: {J}"),"barges-dolonne":(LW,0,0,"'uncovered at low water'"),
"the-blackstone-dartmouth":(HW,3,None,f"'always above the water': {J}, three metres"),"les-hanois":(HW,3,None,f"'always above water': {J}, three metres"),"la-corbiere":(HW,10,None,f"a great rock: {J}, ten metres"),
"the-paternosters":(HW,5,None,f"'several above water': {J}, five metres"),"les-dirouilles":(HW,3,None,f"'two high conical rocks' in it: {J}, three metres"),"le-grand-jardin":(HT,0,None,f"'a rock under water' (Faden) with a beacon on it: {J}, at half tide"),
"the-stags":(HW,2,None,f"rocks seen from the offing: {J}, two metres"),"gear-rock":("2 hours' flood",0,0,"'covered at one-third flood'"),"bishop-rock":(HW,3,None,f"'always above water': {J}, three metres"),"crim-rocks":(HW,3,None,f"'always above water': {J}, three metres"),
"nut-rock":(HW,3,None,f"a mark for the berth, and so seen: {J}, three metres"),"les-moines":(HW,5,None,f"'above water': {J}, five metres"),"le-coq":(HW,2,None,f"no word of its height: {J}, as the file has it, a rock that stands"),
"la-parquette":("5 hours' flood",0,0,"'most commonly above water'"),"le-mengam":(HW,-.5,0,f"'always above water except at spring tides': {J}, half a metre"),"ar-men":(HT,0,0,f"one of the ledge's, 'appearing according to the tides': {J}"),
"la-lavandiere":(HW,2,None,f"'a single rock', pushed off with an oar: {J}, two metres"),"pierre-blanche-bas":(HW,1,None,f"drawn as a rock that stands: {J}, a metre"),"les-triagoz":(HW,5,None,f"a reef seen from the offing: {J}, five metres"),
"pont-des-chats":(HT,0,0,f"'ledges of rocks', and no word of their height: {J}"),"chaussee-de-sein":(HT,0,0,"'the others appearing according to the tides'"),"leixoes":(HW,3,None,f"'always above water': {J}, three metres"),"filgueira":(HW,2,None,f"'always visible': {J}, two metres")}
t=load_tide(); rows=[]
for f in sorted(glob.glob("data/charts/features/*.yaml")):
    s=open(f,encoding="utf-8").read(); s0=s; d=yaml.safe_load(s); fs=d["features"] if isinstance(d,dict) else d
    for x in fs or []:
        if x["id"]=="seven-stones": at=None; h=0
        elif x["id"] not in T: continue
        else: at,m,h,words=T[x["id"]]
        i=re.search(r"(?m)^( *)- id: "+re.escape(x["id"])+r" *$",s); a=i.start(); n=re.search(r"(?m)^ *- id: ",s[i.end():]); b=i.end()+n.start() if n else len(s); e=s[a:b]; e2=e
        if h==0 and x.get("height_m"):
            e2,k=re.subn(r"(?m)^( *)height_m: *\S+.*\n",lambda z:f"{z[1]}height_m: 0  # {x['height_m']:g} before, a rock that never covers\n",e2,count=1); assert k==1
        if at:
            assert x.get("dries_m") is None and "at" not in x,x["id"]
            new=round(H.level_m(t,Position(x["lat_deg"],x["lon_deg"]),at)+m,1); ind=re.search(r"(?m)^( +)kind:",e)[1]; q='"%s"'%at if "'" in at else at
            block=f"{ind}dries_m: {new:g}  # none before; worked out from the next two lines (tools/chart_heads.py)\n{ind}at: {q}\n{ind}at_m: {m:g}  # {words}\n"
            e2,k=re.subn(r"(?m)^( *height_m:.*\n)",lambda z:z[1]+block,e2,count=1); assert k==1,x["id"]; rows.append((x["id"],x.get("height_m"),new,at,m))
        s=s[:a]+e2+s[b:]
    if s!=s0: open(f,"w",encoding="utf-8").write(s); yaml.safe_load(s)
print(len(rows),set(T)-{r[0] for r in rows})
for r in rows: print("%-26s %5s -> %5.1f  %-16s %+.2f"%r)
