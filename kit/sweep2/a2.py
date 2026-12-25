exec(open("/tmp/claude-0/s/090418368502/scratchpad/p147/sweep2/fit.py").read())
B=1.6718/1.8288; R=1.624/1.8288; NM=1852
fit("collo",(13.5*R,18*B),[("collo",304,326,0,3500)])           # the town NW (Derrotero, true); the mosque NNW by compass is 320
fit("bona",(14.5*R,16.5*R),[("fort-genois",10,30,0,1500)],shore=(300,700))   # Berard N 20 E, 2 1/2 cables off
fit("bona",(14.5*R,16.5*R),[("fort-genois",350,40,0,2500)])
fit("tabarka",(9*B,10*B),[("tabarka-island",255,295,700,1400)])    # half a mile east of the island
fit("tabarka",(7*R,10*B),[("tabarka-island",250,300,700,1600)])
fit("bizerta",(9*B,10*B),[("bizerta",250,290,1852,3600)],reach=3000)     # a long mile east of the Marina
fit("bizerta",(9*B,10*B))
fit("la-goletta",(5,6),[("cape-carthage",5,17,0,12000),("la-goletta",242,253,0,9000)])   # W. Smith: compass NNE1/2E to NE by N; NW by W to W, 17 W
fit("la-goletta",(5,6),[("cape-carthage",0,20,0,12000),("la-goletta",240,290,0,9000)])
fit("porto-farina",(5*B,6*B),shore=(1500,2600))
fit("porto-farina",(5*B,6*B))
