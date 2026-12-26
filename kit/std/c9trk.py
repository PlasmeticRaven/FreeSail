import sys, os, warnings, math; warnings.simplefilter('ignore'); sys.path.insert(0, os.getcwd())
from pathlib import Path
from freesail.world.scenarios import begin, load_scenario, make_scenario_world
sf = load_scenario(Path('data/scenarios/dispatches-falmouth.yaml')); sf.seed = int(sys.argv[1]); w = make_scenario_world(sf); begin(w, sf); n = 0
while w.clock.tick < int(sys.argv[2]) * 60:
    w.run(30); q = w.position; dy = w.ship.dyn; d = w.chart.depth_at(q); L = list(w.log)
    for e in L[n:]:
        if e.kind in ('order.accepted','captain.state','captain.plan','ship.tacked','ship.wore','ship.aground','ship.aback','helm.box_off','lookout.land_ahead') : print(f'      {e.tick//60:3d}m {e.kind} [{str(e.actor)[:28]}] {e.text[:170]}')
    n = len(L)
    wf = math.degrees(w.wind.direction_from) % 360; h = math.degrees(dy.heading) % 360
    if w.clock.tick % 60 == 0: print(f'{w.clock.tick//60:3d}m {q.lat_deg:.5f} {q.lon_deg:.5f} head {h:3.0f} off wind {(h-wf+180)%360-180:4.0f} u {dy.u/0.5144:4.1f} helm {dy.helm_mode.name:12s} chart {d:.1f} tide {w.tide_height_m:.1f}')
    if w.ground.aground: break
