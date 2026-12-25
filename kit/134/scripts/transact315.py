"""A far trader's landing at every port of a world with every port: does her next voyage's intent read?"""
import sys, collections
from datetime import datetime
from types import SimpleNamespace
from freesail.core.world import Scenario
from freesail.world.business import transact
from freesail.world.captains import read_intent, Intent
from tests.test_brains import FRIGATE, make_world
for ports in (None, ["la-goletta","port-mahon","algiers","bona","toulon","marseille","palermo","trapani","cagliari","girgenti","malta"]):
    kw = {} if ports is None else {"ports": ports}
    w = make_world(7, FRIGATE, Scenario(start_time=datetime(1805,6,12,10,0), wind_from_deg=270.0, wind_speed_kn=14.0, gustiness=0.0, variability=0.0,
        position={"lat_deg":37.5,"lon_deg":10.5}, region="tunis-coast" if ports else "channel-west", nation="britain", **kw))
    table = w.ports.ports; print("ports", len(table))
    said = collections.Counter(); raised = []
    for p in list(table.values()):
        for o in table.values():
            if o is p: continue
            class Br:
                intent = Intent("trade", "x", cargo="", tons=40.0, origin=o.id, destination=p.id); vessel = SimpleNamespace(id="v"); _departing=""; planned=False
                def set_intent(self, words, free=False):
                    said[words.split(" to ")[-1]] += 1; self.intent = read_intent(w, words, free)
            try: transact(w, Br(), p.id)
            except ValueError as e: raised.append((p.id, o.id, str(e)[:80]))
    print("neither end the Goletta:", [r for r in raised if "la-goletta" not in r[:2]][:5]); print("landings", sum(said.values()), "raised", len(raised), raised[:6], collections.Counter(r[2] for r in raised))
