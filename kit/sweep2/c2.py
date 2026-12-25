exec(open("/tmp/claude-0/s/090418368502/scratchpad/p147/sweep2/fit.py").read())
B=1.6718/1.8288; NM=1852
fit("angra",(30*B,40*B),[("monte-brasil",250,300,0,3500)],say=4)           # east of Monte Brasil (his compass, 20 W or so)
fit("horta",(35*B,40*B),[("horta-town",240,310,1900,3000)],say=4)           # a mile and a quarter from the town
fit("lagos",(15*B,17.5*B),[("ponta-da-piedade",195,245,900,2600)],say=4)     # a frigate in sixteen; the line ENE of the point, a mile, in twenty
fit("lagos",(19*B,21*B),[("ponta-da-piedade",215,240,1500,2300)],say=3)
fit("alderney",(5,10),[("braye",180,250,0,1500)],say=5,apart=120)
fit("st-peter-port",(9,16),[("castle-cornet",185,240,400,1400)],say=5,apart=120)
fit("le-havre",(2.8,4),[("cap-de-la-heve",300,345,1000,3200),("le-havre",95,150,1000,3200)],say=5,apart=120)
fit("dunkirk",(6,8),[("dunkirk-risban-light",120,175,0,3500)],say=4)         # to the west
fit("dunkirk",(8.8,10),[("dunkirk-risban-light",185,260,0,3500)],say=4)       # to the east, close to the jetties
fit("la-rochelle",(5,8),say=5,ship="frigate-36")
fit("le-palais",(8,15),[("palais-castle",180,260,300,2500)],say=5)
fit("morlaix",(6,7),say=5,apart=80)
fit("morlaix",(5,7),say=5,apart=80,ship="merchant-brig")
fit("san-sebastian-de-la-gomera",(7,15),[("san-sebastian-gomera-town",280,340,0,1500)],shore=(150,300),say=4,apart=80)
fit("san-sebastian-de-la-gomera",(7,15),[("san-sebastian-gomera-town",280,340,0,1500)],say=4,apart=80)
fit("santa-cruz-de-tenerife",(26,35),shore=(300,1100),say=5)
