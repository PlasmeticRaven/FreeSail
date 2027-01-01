import sys,os,re; sys.path.insert(0,os.getcwd()); sys.path.insert(0,'tools')
from checkpoint_names import scenario_world
from freesail.core import replay as R
from freesail.api.session import ship_factory
from pathlib import Path
G=os.environ['S']+'/gl/'; mode=sys.argv[1]
def chase(w): return {k:(v if not hasattr(v,'__dict__') else vars(v)) for k,v in w.ship.extra.items() if re.search('chas|station|keep',k,re.I)}
def show(w,t): 
    print('  ',t,'tick',w.clock.tick,'heading',round(w.ship.heading*57.3)%360,'|',str(w.submit('the chase').text)[:200]); print('      held:',str(chase(w))[:300])
if mode=='make':
    w=scenario_world(Path(G+'two.yaml'),120)
    for i in w.readings["strangers"]["items"]: print('     ',i['id'],i['words'][:120])
    far=[i for i in w.readings["strangers"]["items"] if i['id']=='zuleka'][0]
    words=f"a brig {far['relative']}, bearing {far['bearing']}, distant {far['words'].split('distant ')[1].split(':')[0].split(',')[0]}"
    for name,o in (('chase','give chase to '+words),('station','keep station two cables astern of '+words),('sail','give chase to the sail to leeward')):
        g=scenario_world(Path(G+'two.yaml'),120); e=g.submit(o); print('  ',o,'->',e.text[:170]); g.run(600); R.save_to_file(g,Path(G+name+'.json')); show(g,'as saved')
else:
    for name in('chase','station','sail'):
        for how in('checkpoint','replay'):
            cp=R.checkpoint_path(Path(G+name+'.json')); hid=Path(str(cp)+'.off')
            if how=='replay': cp.rename(hid)
            try:
                g,rep=R.load_report(Path(G+name+'.json'),ship_factory); print('==',name,'by',rep.how,'| the load says:',' / '.join(rep.words)[:700], '| partings',str(getattr(g,'replay_partings',None))[:300]); show(g,'opened')
                for e in g.log:
                    if re.search('chase to|Keeping two',e.text): print('      log:',e.text[:150])
            finally:
                if how=='replay': hid.rename(cp)
