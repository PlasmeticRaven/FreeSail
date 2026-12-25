# the words of a refused save, at the console's door and by the function, by each way of asking; and of an unknown entry's neighbours
import json,sys,pathlib,argparse
sys.path.insert(0,'.')
from freesail.core import replay
from freesail.api.session import ship_factory
from freesail.ui.console import start_world, loaded_words
from tests.test_clock_fault import frigate_world,_held
D=pathlib.Path(sys.argv[1]); D.mkdir(exist_ok=True,parents=True)
w=frigate_world(); _held(w,'second officer'); w.run(20); w.submit('say well'); w.run(20); p=D/'g.json'; replay.save_to_file(w,p); base=json.loads(p.read_text())
def t(tag,ch,until=None,anyway=False,cp=True):
    d=json.loads(json.dumps(base)); ch(d); q=D/'q.json'; q.write_text(json.dumps(d)); c=q.with_suffix('.checkpoint'); c.unlink(missing_ok=True)
    if cp: c.write_bytes(p.with_suffix('.checkpoint').read_bytes())
    try: g,_=start_world(argparse.Namespace(load=str(q),until=until,replay_anyway=anyway)); print('##',tag,'LOADED',loaded_words(g,'q.json'))
    except SystemExit as e: print('##',tag,'EXIT\n',e)
    except Exception as e: print('##',tag,type(e).__name__,'\n',str(e)[:900])
new={'name':'m9a','rules':'ffff000011112222'}
t('an unknown input, newer stamp',lambda d:(d['inputs'].append({'tick':30,'actor':'captain','kite_flown':1}),d.update(build=new,builds=[new])))
t('the same, anyway, until 10',lambda d:(d['inputs'].append({'tick':30,'actor':'captain','kite_flown':1}),d.update(build=new,builds=[new])),10,True)
t('an unknown act, this build stamp',lambda d:d['station_acts'].append({'tick':30,'station':'second officer','after_inputs':1,'whistled':{}}))
t('an unknown input, OLDER build',lambda d:(d['inputs'].append({'tick':30,'actor':'captain','old_thing':1}),d.update(build={'name':'m7b','rules':'00001111aaaabbbb'},builds=[{'name':'m7b','rules':'00001111aaaabbbb'}])))
t('no stamp',lambda d:(d['inputs'].append({'tick':30,'old_thing':1}),d.pop('build'),d.pop('builds',None)))
t('nothing unknown',lambda d:None)
