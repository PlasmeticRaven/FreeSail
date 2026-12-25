import sys,os; sys.path.insert(0,os.getcwd())
from freesail.world import regimes; from freesail.world.chart import load_chart; from freesail.world.tide import load_tide
from freesail.world.ports import load_port,port_files; from freesail.world.geo import Position
c=load_chart("atlantic-east"); t=load_tide(); H="smack merchant-brig corvette-20 frigate-36 sixty-four seventy-four three-decker".split()
F={h:regimes.figures_of_file(f"data/ships/{h}.yaml") for h in H}
def row(n,p): print(f"{n:26s}",f"{c.depth_at(p)/1.8288:5.1f} fm"," ".join(f"{h}:{'yes' if regimes.floats_on_her_circle(c,t,p,F[h]) else 'NO'}" for h in H),flush=True)
for k in "boulogne cabras ceuta villefranche rosas lisbon bougie marsaxlokk scilla milazzo lampedusa lipari santa-cruz-de-la-palma rochefort".split(): row(k,load_port(port_files()[k],c).anchorage.position)
if len(sys.argv)>1:
    for n,a,b in (("scilla 120 N",38.2546,15.71),("scilla 170 N",38.255,15.71),("scilla 440 WSW",38.25249,15.70512),("scilla 480 W",38.25305,15.70453),("scilla 740 NE",38.25807,15.71617),("lipari b",38.4690,14.9590),("lampedusa 620",35.49272,12.60433)): row(n,Position(a,b))
