"""Saves made aboard and in the boat, with a fog pinned and with none. make-saves.py K OUTDIR"""
import sys; K,O=sys.argv[1:3]; exec(open(K+'/where.py').read()); from freesail.core import replay
for fog in (True,False):
    w=game(K+'/../sight/busy-sea.yaml',sky=dict(sky='thick',weather='fog',visibility='a cable') if fog else None,start='1805-06-12T10:00'); w.submit('heave to'); w.run(900); t='fog' if fog else 'none'
    replay.save_to_file(w,f'{O}/{t}-aboard.json'); print(w.submit('go to the boat').kind); w.run(300); replay.save_to_file(w,f'{O}/{t}-boat.json')
