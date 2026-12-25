exec(open("/tmp/claude-0/s/090418368502/scratchpad/p147/sweep2/fit.py").read())
B=1.6718/1.8288; R=1.624/1.8288
print("gorgona", [k for k in c.features if "gorgon" in k]); G=[k for k in c.features if "gorgon" in k]
# Naples (Smith 1818): St Elmo on, or a little open to the westward (left) of, the light-house; Posilipo a sail's breadth or two open to the southward (left, looking west) of the Castle dell'Ovo
t1=opened("naples-lanterna","sant-elmo",-3,0.7); t2=opened("castel-dell-ovo","posillipo-point",-8,-0.2)
fit("naples",(14,18),test=lambda q:t1(q) and t2(q),say=5,apart=80)
fit("naples",(10,18),test=lambda q:t1(q),say=5,apart=120)
# Gaeta: north of the town, 2 cables from the land in 12 to 14 brazas; 10 to 12 fathoms N and NW of the town
fit("gaeta",(10,12.8),[("gaeta",165,235,0,3500)],say=4)
# Leghorn: Gorgona's south end just open to the northward (right, looking west) of the Malora tower; the light-house SSE1/2E to SE by S by compass, 128 to 146 true
if G:
    t=opened("meloria-tower",G[0],-1.5,3); fit("leghorn",(5.5,7),[("leghorn-light",122,152,0,5000)],test=t,say=4,reach=3500)
fit("leghorn",(5.5,7),[("leghorn-light",122,152,0,5000)],say=4)
# San Fiorenzo: 9-10 fathoms, 3 or 4 cables off; town SSE, Porto Forno WNW, Mortella NNW by compass (139, 274, 319 true)
fit("san-fiorenzo",(8.7,10.5),[("san-fiorenzo",126,162,0,4000),("fornali-tower",255,292,0,3000)],say=4)
fit("san-fiorenzo",(8.7,10.5),shore=(450,800),say=4)
fit("san-fiorenzo",(8.7,14),[("san-fiorenzo",126,162,0,4000),("mortella-tower",305,335,0,6000)],say=4)
