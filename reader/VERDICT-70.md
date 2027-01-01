# Verdict 70: package 148's faults 577 and 595 (bc00a4fb8), 595's side

**bc00a4fb8ada4f23063414791653d072fa43aaf1: PASS on my side. One place of its own NOT SETTLED list is a fault that
ordinary play reaches: `Harness._tell_his_own_ship`. It is the trunk's, not this hash's; its mend is five words, tried. I
would have it in this hash.**

Python 3.11. Every model is a stand-in. 577's side is the view's reader's; I read its two files in Notes 65.

## The one question

- **In play nothing changes** (READ): `awaited` is true only for a station a replay restores ahead, so `there` gives back
  the harness itself, and `holds_now` is the old question. `is True` lets a test's stand-in through, as it says.
- **No reader of consent asks it, and none is changed by it.** No consent file is touched.
- **The readers I searched and found still asking the old question** are sound, but for the one below (READ): they ask
  `started` too (`_stations_held`, `crews.model_held`, the captain's own holder, a station's book); or the deck, which one
  made ahead has not; or they run at a load's end, when none is ahead.
  - `reckoning._holder_of` looked open: the player gives "my reckoning is ..." at the prompt, and a model comes to the
    captain's station after. Played, to past noon: both replays as played. The prompt's word does not go by that road.
  - `ships.kept_by_a_station`: where nobody held her, she is put out of the world, and no door comes to her after. So one
    made ahead cannot be read there in place of nobody.

## The NOT SETTLED list

| Place | Can one made ahead be read there as held? |
|---|---|
| `harness._tell_his_own_ship` | **YES, and the replay parts.** OBSERVED, below |
| `harness.move_to` | not that I found. Played: a captain goes aboard another ship, comes home, goes again, and another has his station after: with the mend above both replays are as played |
| `movement`, the going home (two places: the name at home taken, his post taken) | the same play goes through both: as played |
| `movement`, the deck before he goes ashore | no: one made ahead has no deck (READ) |
| `movement._unbind_visit` | a visitor's voice, and a seat given later under that same name: it could be (READ, not played) |

**`_tell_his_own_ship`, played.** A brig's captain, a model's, goes aboard the frigate by his boat, and stands down
there. His ship is told, and her rules' captain commands her. Fifteen minutes on another model takes her captain's
station.

- By the transcript both logs part: "The captain's station of this ship was let go aboard the Amazon ...; the rules-based
  captain commands her." is not said, and nobody commands her until the second captain comes. By the acts: as played.
- **Why:** it asks whether another has her captain's station, and finds the one made ahead.
- **Least mend, tried:** `h._is_captains and not h.awaited and not h.agent.released`. Then all of it is as played: with
  the second captain at once or fifteen minutes on, with an officer in his place, and after an earlier visit and return.
- The file is the same on the trunk.

## Plants: four; three caught

| Plant (by `test_stations_made_ahead.py` and `test_seats_made_ahead.py`) | |
|---|---|
| a station made ahead is there | 10 failed |
| the player's seat asks the old question | 3 failed |
| a sleeping ship counts one not there | 1 failed |
| `Stations.unbind` stands down one not there | **none: no test holds it** |

## What ran

Slow tests in, none failed: **148** (stations_made_ahead, seats_made_ahead, director_door, crews, seated_later).

## Not checked

The wide set; Linux's run; the checkpoint's road for the play above (it holds the play itself).

## Probe: the visiting captain

```python
import sys,json,tempfile,pathlib; T=sys.argv[1]; sys.path[:0]=[T,T+"/tests"]
import test_visitor_ashore as V
from test_visitor_ashore import *
from freesail.agents.agent import captain as captain_station
from freesail.agents import harness as HM
CALLS=[]; f0=HM.Harness._tell_his_own_ship
def watch(self):
    if self.visiting:
        from freesail.world.movement import hull_of, own_post
        ship,post=own_post(self); hers=hull_of(self.world,ship); o=[(h.ident,h.awaited,h.agent.released) for h in (getattr(hers,"agents",None) or {}).values() if h is not self]; CALLS.append((self.ident,self.agent.released,o))
    return f0(self)
HM.Harness._tell_his_own_ship=watch
for gap in (900,0):
  for st in ("captain","officer"):
    w,lynx=V.at_falmouth(); pol=SamplingPolicy.in_lockstep(300,"notable","urgent"); bells=Reply(calls=[call("stand_by",until="eight bells")]); sent=[]
    def comes(last,turns):
        if sent: return bells
        sent.append(1); return Reply(calls=[call("submit_order",text="send the boat to the frigate with the captain")])
    h=Harness(lynx,captain_station(pol,world=lynx),Fake([comes],loop=True)); h.start()
    V._run_until(w,lambda: h.visiting and not lynx.dealings.boat.away,2.0)
    h.door_act("stand_down","to rest","its own word"); w.run(gap)
    from freesail.agents.agent import STATION_FACTORIES
    mk=captain_station if st=="captain" else STATION_FACTORIES["officer of the watch"]
    try: k=Harness(lynx,mk(pol,world=lynx),Fake([lambda a,b:bells],loop=True)); k.model_name="another"; k.start()
    except Exception as e: print("SEAT",repr(e)[:200]); continue
    w.run(600); marks=(lynx.captain.seated,lynx.captain.stand_in); p=pathlib.Path(tempfile.mkdtemp())/"g.json"; replay.save_to_file(w,p); d=json.loads(p.read_text())
    for road in (replay.BY_TRANSCRIPT,replay.BY_ACTS):
        CALLS.clear()
        try: c=replay.replay(json.loads(json.dumps(d)),ship_factory,road=road); x=c.hulls[lynx.id]; print("gap",gap,st,road,"| ours same",c.log.digest()==w.log.digest(),"| hers same",x.log.digest()==lynx.log.digest(),"| marks",marks,(x.captain.seated,x.captain.stand_in),"| told with others:",CALLS[:4])
        except Exception as e: print(road,"ERR",repr(e)[:300]); continue
        if x.log.digest()!=lynx.log.digest(): print("   ",[(a.tick,a.text[:150],"<>",b.tick,b.text[:150]) for a,b in zip(lynx.log.all(),x.log.all()) if (a.tick,a.text)!=(b.tick,b.text)][:2])
```
