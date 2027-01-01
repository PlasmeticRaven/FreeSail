import sys,os,copy; S='SCRATCH'; os.chdir(S+'/b1'); sys.path.insert(0,os.getcwd()); sys.path.insert(0,'tests')
from pathlib import Path; import yaml,tempfile
from rig_fixtures import write_ship; from freesail.world.ships import sweeps_kn_of; import freesail.world.ships as V
V.SWEEPING_HOURS=0.0
for n,k in ((16,3),(16,5)):
    d=yaml.safe_load(Path('data/ships/brig.yaml').read_text()); d['sweeps'].update(number=n,men_each=k); print('brig',n,'of',k,'fresh balance',sweeps_kn_of(str(write_ship(d,Path(tempfile.mkdtemp()),'b'))),'kn, men',n*k)
for s in 'xebec brig cutter lugger privateer-schooner hermaphrodite-brig corvette-20 polacre-of-war coastguard-tartane frigate-36 topsail-schooner'.split():
    f={'frigate-36':'with sweeps','topsail-schooner':'with sweeps','lugger':'gun lugger 1795'}.get(s,''); out=[]
    for h in (0.,1.,2.,3.,4.): V.SWEEPING_HOURS=h; V.sweeps_kn_of.cache_clear(); out.append(V.sweeps_kn_of(f'data/ships/{s}.yaml',f))
    from freesail.ship.loader import load_ship
    sp=load_ship(f'data/ships/{s}.yaml',f or None); cr=sp.spec.crew; print(s,out,'sweeps',sp.spec.sweeps.number,'x',sp.spec.sweeps.men_each,'people',getattr(cr,'total',None) or getattr(cr,'complement',None), 'tonnes',round(sp.hull.mass/1000) if hasattr(sp.hull,'mass') else '')
