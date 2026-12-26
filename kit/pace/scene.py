"""One of the four scenes, settled as its truth settles it. scene.build(NAME) -> world. Run with cwd = the tree."""
import os, sys, warnings
warnings.simplefilter('ignore')
ROOT = os.getcwd(); sys.path[:0] = [ROOT, ROOT + '/tests']
def build(name):
    import test_known_truths as m
    units = m.units
    if name == 't51':
        return m.the_gate_day(until=1000, saves=())[0]
    if name == 'sys':
        return m.the_gate_day_under_systems(until=1000, saves=())[0]
    if name == 'region':
        from freesail.world.scenarios import begin, load_scenario, make_scenario_world
        sf = load_scenario(m.GATE_5A_DAY)
        sf.scenario.position = dict(m.OFF_FALMOUTH)
        sf.scenario.latitude_deg = m.OFF_FALMOUTH['lat_deg']
        sf.scenario.region = m.CHART_REGION
        w = make_scenario_world(sf); begin(w, sf); m.run(w, 1000); return w
    if name == 'convoy':
        from freesail.world.geo import destination
        from tests.test_brains import put
        from tests.test_squadrons import convoy_world
        w, sq, harpy = convoy_world(brains=(False,) * 6, cap=0)
        p = destination(harpy.position, 45.0, 5.0 * units.NAUTICAL_MILE)
        put(w, 'schooner', 'france', {'lat_deg': p.lat_deg, 'lon_deg': p.lon_deg},
            'patrolling off the Lizard within 20 miles',
            intent='cruise for prizes off the Lizard within 20 miles', name='Vengeur')
        w.run(600); return w
SCENES = ('t51', 'sys', 'region', 'convoy')
