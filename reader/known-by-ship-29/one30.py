# a game of ONE crewed ship, with letters and people about her: everything the changed questions are asked for
import sys,os,hashlib,json; sys.path.insert(0,os.getcwd())
import freesail.api.sail_keys as K, freesail.core.world as CW
class _S: token_hex=staticmethod(lambda n:'ab'*n)
K.secrets=_S; CW.rules_fingerprint=lambda *a:'the same'
from freesail.core import replay; from freesail.api.session import ship_factory
from tests.test_crews import hove_to_world
from freesail.agents import director as D
from pathlib import Path
w=hove_to_world(); D.set_brief(w,'quiet-passage',source='t')
def wo(x): e=w.world_order(x); print('W',x[:70],'|',e.data.get('result'),'|',e.text[:200]); w.run(5)
def o(x): e=w.submit(x); print('O',x,'|',e.kind,'|',e.text); w.run(5)
wo('aboard: a letter from the admiral to the captain, on the cabin table, sealed: "One."')
wo('aboard: a letter from Mr Pearce to the port admiral, in the hold: "Two."')
wo('aboard: a letter from the consul to the captain, in the boat: "Three."')
wo('aboard: a sealed packet, in the keeping of Mr Pearce, from the Custom House')
wo('person: make "Mr Kitto", a passenger, on the quarterdeck'); wo('aboard: a letter from Mr Kitto to his wife, in the keeping of Mr Kitto: "Four."')
wo('person: make "Mr Ware", a pilot, ashore at Falmouth')
for x in('read the letter','take the letter','read the first letter','the people','where is Mr Kitto','go to the cabin','read the letter','take the letter','take the letter','give the letter to Mr Pearce','come on deck','read the letter','give the letter to the first lieutenant','take the packet','take the packet from Mr Pearce','the people','go to the boat','read the letter','take the letter','come on deck','read the second letter','put the letter on the binnacle','read the other letter','throw the packet overboard','the people'): o(x)
wo(f'say as {w.people.captain.name}: I am the player.'); wo('say as Mr Pearce: Two sail in sight.'); wo('say as Mr Kitto: I am ill.'); wo('person: "Mr Kitto" is dead'); o('the people'); o('read the letter')
p=Path(sys.argv[1]); replay.save_to_file(w,p); a,r=replay.load_report(p,ship_factory); c=replay.replay(json.loads(p.read_text()),ship_factory)
for x in(w,a,c):
    x.run(900); b=replay.checkpoint_bytes(x).replace(b'scratchpad/m1',b'scratchpad/m0'); print(r.how,x.log.digest()[:16],hashlib.sha256(b).hexdigest()[:16],replay.save_digest(x.save())[:16])
