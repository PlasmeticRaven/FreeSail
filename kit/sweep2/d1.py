exec(open("/tmp/claude-0/s/090418368502/scratchpad/p147/sweep2/fit.py").read())
B=1.6718/1.8288
fit("naples",(14,18),[("naples-lanterna",325,350,700,1852)],say=5,apart=80)     # SSE of the light, less than a mile (Derrotero)
fit("san-fiorenzo",(7.8,10.5),[("san-fiorenzo",125,165,0,4000),("fornali-tower",250,292,0,2500)],say=4)
fit("angra",(30*B,40*B),[("monte-brasil",240,280,0,3500)],say=4)
fit("girgenti",(6.3,10),[("girgenti-mole",0,360,2050,2600)],say=4)
fit("girgenti",(7,10),say=4,reach=3500)
fit("augusta",(7.3,11),[("augusta",20,150,400,2100)],say=4)
fit("santa-cruz-de-tenerife",(6,35),say=6)
fit("santa-cruz-de-tenerife",(6,35),say=6,ship="merchant-brig")
fit("tabarka",(7*R if 0 else 6.2,9.2),[("tabarka-island",225,290,700,1900)],say=4,apart=100)
fit("st-pauls-bay",(6,10),say=6,apart=100,ship="seventy-four")
fit("ivica",(6.3,7.5),say=4,apart=80,ship="seventy-four")
fit("lampedusa",(5,6),say=1) if 0 else None
