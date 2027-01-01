from lib import *
from dataclasses import replace
w,h=make([(0,12),(30,20)]); w.run(900); q(w,'go to the boat'); q(w,'hail the ship: run down to me','signal the ship','say to the officer: bring the ship down to me','tell the officer of the watch to run down to us','steer for the boat','the ship: make sail','pull for the ship','pull for the Harpy','go aboard the Harpy','come alongside the Harpy','where is the ship','the sea','how long will she live')
print('--- an older captain dead by another road'); w,h=make([(0,12),(30,20)]); c=w.people.captain
b=w.ship.extra['crew'].by_id.get(c.sailor_id); t=w.clock.tick
from freesail.crew import health as H
print([n for n in dir(H) if 'kill' in n or 'dead' in n or 'die' in n or 'lose' in n])
