exec(open("/tmp/claude-0/s/090418368502/scratchpad/p147/sweep2/fit.py").read())
import re
s=open("/home/user/wt-kit/docs/design/Report-Package147-DepthSweep.md").read(); files=port_files()
N={"Morlaix":"morlaix","Naples":"naples","Alderney":"alderney","St Peter Port":"st-peter-port","Almería":"almeria","Ivica":"ivica","Le Havre":"le-havre","La Rochelle":"la-rochelle","Maddalena":"maddalena","Tarifa":"tarifa","St Paul's Bay":"st-pauls-bay","Leghorn":"leghorn","Licata":"licata","Bizerta":"bizerta","Dunkirk":"dunkirk","Horta":"horta","Le Palais":"le-palais","La Goletta":"la-goletta","Carloforte":"carloforte","Tangier":"tangier","Porto Farina":"porto-farina","San Sebastian de la Gomera":"san-sebastian-de-la-gomera","Collo":"collo","Reggio":"reggio","Gaeta":"gaeta","Angra":"angra","Girgenti":"girgenti","Trapani":"trapani","San Fiorenzo":"san-fiorenzo","Tabarka":"tabarka","Lagos":"lagos","Bona":"bona","Cagliari":"cagliari","Augusta":"augusta","Santa Cruz de Tenerife":"santa-cruz-de-tenerife"}
for l in s.split("\n"):
    m=re.match(r"\| \*\*(.+?)\*\*",l)
    if not m: continue
    k=N[m[1]]; cells=[x.strip() for x in l.strip("|").split("|")]; mk=load_port(files[k],c).anchorage
    now=c.depth_at(mk.position)/FM; fig=(mk.depth_m or 0)/FM
    a=re.match(r"([\d.]+), fig\. ([\d.]+)",cells[1]); w="" if a and abs(float(a[1])-now)<.06 and abs(float(a[2])-fig)<.06 else f"NOW? {now:.1f} {fig:.1f}"
    p=re.search(r"([\d.]+) N ([\d.]+) ([EW])",cells[4]); t=""
    if p:
        q=Position(float(p[1]),float(p[2])*(1 if p[3]=="E" else -1)); br,d=bd(mk.position,q); mv=re.search(r"([\d,]+) m ([NESW]{1,3}),",cells[4]); dep=re.search(r"m [NESW]{1,3}, ([\d.]+)",cells[4])
        t=f"{d:.0f} {P(br)} {c.depth_at(q)/FM:.1f} fm frigate {'yes' if regimes.floats_on_her_circle(c,T,q,FIG['frigate-36']) else 'NO'} brig {'yes' if regimes.floats_on_her_circle(c,T,q,FIG['merchant-brig']) else 'NO'} | page: {mv and mv[1]} {mv and mv[2]} {dep and dep[1]}"
        if not(mv and abs(float(mv[1].replace(',',''))-d)<25 and mv[2]==P(br) and dep and abs(float(dep[1])-c.depth_at(q)/FM)<.11): t+="   <<<"
    print(f"{k:28s}{w} {t}")
# Cagliari: Sant'Elia 97 true; the chart's water
e=c.features["cape-sant-elia"].position
for d in (3600,4000,4400): q=dp(e,277,d); print("Elia at 97, off",d,round(c.depth_at(q)/FM,1),"fm; mole bears",round(bd(q,c.features["cagliari-mole"].position)[0]))
for d in (2600,3000,3400,3800): q=dp(e,302,d); print("Elia at 122, off",d,round((c.depth_at(q) or 0)/FM,1),"fm; mole",round(bd(q,c.features["cagliari-mole"].position)[0]),round(bd(q,c.features["cagliari-mole"].position)[1]))
