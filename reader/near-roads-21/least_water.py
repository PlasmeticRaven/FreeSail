import sys,os; sys.path.insert(0,os.getcwd())
from freesail.world.chart import load_chart; from freesail.world.ports import load_port,port_files
from freesail.world.geo import destination as D
c=load_chart('atlantic-east')
for k in 'boulogne cabras ceuta villefranche rosas lisbon bougie marsaxlokk scilla milazzo lampedusa lipari santa-cruz-de-la-palma'.split():
    p=load_port(port_files()[k],c).anchorage.position; g=lambda R:min(c.depth_at(D(p,b,r)) or -9 for b in range(0,360,3) for r in range(0,R+1,5))
    print(k,'140: %.1f'%g(140),'150: %.1f'%g(150))
