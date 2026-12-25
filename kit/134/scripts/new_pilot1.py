import sys
from freesail import units
from freesail.world.crews import promote
from freesail.world.geo import bearing_and_distance
from tests.test_brains import put, world_at
nm=lambda a,b: bearing_and_distance(a,b)[1]/1852
w = world_at(50.02, -5.02)   # the player's frigate, about seven miles S of the outer road
port = w.ports.find("Falmouth")
print("player at", w.position, "from the road", round(nm(w.position, port.outer_road.position),2))
w.submit("heave to"); w.run(900)
v = put(w, "merchant brig" if len(sys.argv)<2 else sys.argv[1], "britain", w.position.advanced(2.5*1852, 1.5*1852), "bound for Falmouth", name="Raven")
h = promote(w, v)
from freesail.world.dealings import Dealings
Dealings.pilot_offered = property(lambda self: True)  # as for a ship whose station is held
seenp, seenc = len(w.log), len(h.log)
print("Raven from the road", round(nm(v.position, port.outer_road.position),2), "from the player", round(nm(v.position, w.position),2))
for k in range(180):
    w.run(60)
    for lg,name in ((w.log,"PLAYER"),(h.log,"RAVEN")):
        n = seenp if name=="PLAYER" else seenc
        for x in lg[n:]:
            if x.kind.startswith("port.pilot") or (x.kind.startswith("lookout") and "ilot" in x.text): print("   ",w.clock.tick,name,x.kind,x.text[:170])
        if name=="PLAYER": seenp=len(lg)
        else: seenc=len(lg)
    c = h.dealings._cutter()
    if c is not None and k%10==0:
        print(w.clock.tick, "boat", c.id, c.plan[:1], "to PLAYER", round(nm(c.position,w.position),2), "to RAVEN", round(nm(c.position,h.position),2), "Raven kn", round(h.dealings._ground_speed_kn(),1), "player's own errand", w.dealings.cutter_id)
print("Raven's pilot", h.dealings.pilot, "player's", w.dealings.pilot, "errand", h.dealings.cutter_errand)
