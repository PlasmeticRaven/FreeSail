import sys; sys.path.insert(0, "/scratch")
from scene315 import *
from freesail.world import squadrons
def go(desc, intent, brain, seed=7):
    w = make_world(seed, FRIGATE, Scenario(start_time=datetime(1805,6,12,10,0), wind_from_deg=270.0, wind_speed_kn=14.0, gustiness=0.0, variability=0.0,
        position={"lat_deg":49.5,"lon_deg":-5.5}, region="channel-west", ports=["falmouth","plymouth"], nation="britain"))
    w.crewed_settings = {"cap": 0}; w.run(60)
    far = destination(w.position, 180.0, 12.0*units.NAUTICAL_MILE)
    prey = put(w, "merchant brig", "britain", {"lat_deg":far.lat_deg,"lon_deg":far.lon_deg}, "bound for the Start", name="Prosperous", intent="bound for the Start" if brain else "")
    p = destination(far, 270.0, 0.4*units.NAUTICAL_MILE)
    pv = put(w, desc, "france", {"lat_deg":p.lat_deg,"lon_deg":p.lon_deg}, "cruising off the Lizard within 20 miles", intent=intent, name="Hasard")
    pv.sailing_factor = 1.0; prey.sailing_factor=0.75
    for _ in range(150):
        w.run(60)
        if P.is_prize(prey): break
    print(desc, "brain", brain, "prize", P.is_prize(prey), w.clock.tick, prey.intent_words, prey.brain and prey.brain.intent and prey.brain.intent.kind, prey.role, (P.record_of(prey) or {}).get("how"), (P.record_of(prey) or {}).get("company"))
    a = prey.position
    for h in range(3):
        w.run(3600)
        print("   h", h+1, [str(x)[:60] for x in prey.plan[:1]], prey.state, round(prey.speed_kn,1), "sailed", round(P._bearing_distance(a, prey.position)[1]/1852,2), "from him", round(P._bearing_distance(pv.position, prey.position)[1]/1852,2), pv.brain.state, pv.brain.intent_words)
for d,i in (("frigate","keep the station off the Lizard within 20 miles"),("schooner","cruise for prizes off the Lizard within 20 miles")):
    for br in (True, False): go(d,i,br)
