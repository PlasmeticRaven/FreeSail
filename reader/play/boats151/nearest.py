"""Where a boat goes that is sent to "the nearest frigate", or to a ship no longer there. nearest.py K"""
import sys; K_=sys.argv[1]; exec(open(K_+'/scene.py').read()); w,j=scene(company=False); w0=replay.trial_copy(w,raising=True)
say(w,'send the boat to the nearest frigate with Mr Pearce'); w.run(3000); told(w,600,('boat','person')); say(w,'where is Mr Pearce')
