from lib import *
from freesail.core import replay as R
from freesail.api.session import ship_factory
import pathlib,tempfile
print('=== S2 a save with the rescued aboard')
w,v,h=two_frigates(); us=w.players; hl=h.people.find('the first lieutenant')
goes(w,'Lynx',hl.name,'the frigate'); wait(w,lambda: hl.hull==us.id and not h.dealings.boat.away); end(w,v,h,'ends')
d=pathlib.Path(tempfile.mkdtemp(dir=os.environ['S']+'/p151')); R.save_to_file(w,d/'a.json')
g,rep=R.load_report(d/'a.json',ship_factory); print('  ',rep.how,'|',g.submit(f'where is {hl.name}').text[:130],'|',letters(g))
g.run(600); w.run(600); print('   the same after ten minutes',g.log.digest()==w.log.digest() or 'log parts (I asked one question more)')
