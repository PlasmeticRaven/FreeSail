from lib import *
from freesail.core import replay as R
from freesail.api.session import ship_factory
import pathlib
mode=sys.argv[1]; d=pathlib.Path(os.environ['S']+'/p151/sv'); d.mkdir(exist_ok=True)
if mode=='make':
    w,v,h=two_frigates(); us=w.players
    for x in('aboard: a letter for Rochefort, on the cabin table, sealed: "OURS-R."','aboard: a letter from the consul to the captain, in the hold: "OURS-C."','aboard the Lynx: a letter for Lisbon, on the cabin table, sealed: "HERS-L."'): w.world_order(x,'the director')
    w.submit('send for the surgeon'); w.run(70); print(w.submit('give the letter to the surgeon').text[:200]); w.run(5)
    print(w.submit(sys.argv[2]).text[:120]); w.run(400)
    print(w.submit('read the letter').text[:420]); R.save_to_file(w,d/f'{sys.argv[3]}.json'); print('made',w.clock.tick,len(w.log))
else:
    for how in('checkpoint','replay'):
        import shutil; p=d/f'{how}'; p.mkdir(exist_ok=True)
        for f in d.glob(sys.argv[3]+'*'):
            if f.is_file(): shutil.copy(f,p/f.name)
        g=p/f'{sys.argv[3]}.json'
        if how=='replay': R.checkpoint_path(g).unlink()
        try:
            w,rep=R.load_report(g,ship_factory,replay_anyway=True)
            print(how,'->',rep.how,'|',str(getattr(rep,'note','') or getattr(rep,'words','') or '')[:300],w.clock.tick,len(w.log)); print('    letters',letters(w))
            for e in list(w.log)[-3:]: print('    log:',e.text[:200])
            print('   ',w.submit('read the letter').text[:420]); print('   ',w.submit('where am I').text[:100])
        except Exception as e: print(how,type(e).__name__,str(e)[:300])
