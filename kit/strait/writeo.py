"""writeo.py ROOT: the Strait's harbours from their sheets (rd_*.json) into ROOT/data/charts/overrides/strait/"""
import json, sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from fit import Fit
root = sys.argv[1]; out = f'{root}/data/charts/overrides/strait'; HERE = os.path.dirname(os.path.abspath(__file__))
def pts(name, v, per, ind):
    s = [("[%.5f, %.5f, %s]" % (a[0], a[1], ("%.2f" % a[2]).rstrip('0').rstrip('.'))) if len(a) > 2 else "[%.5f, %.5f]" % tuple(a) for a in v]
    return f"{ind}{name}: [" + f",\n{ind}  ".join(", ".join(s[i:i+per]) for i in range(0, len(s), per)) + "]\n"
def controls(fits):
    L = ["control_points:\n"]
    for f, src in fits:
        F = Fit(f'{HERE}/{f}')
        for n in F.use:
            x, y, la, lo = F.d['points'][n]; L.append('  - {name: "%s", sheet_px: [%d, %d], lat_deg: %.5f, lon_deg: %.5f, residual_m: %d, source: "%s"}\n' % (n[0].lower()+n[1:] if n.startswith('The') else n, x, y, la, lo, round(math.hypot(*F.res(n))), src.get(n, src['*'])))
    return "".join(L)
def harbour(id_, name, rd):
    d = json.load(open(f'{HERE}/rd_{rd}.json')); return f'  - id: {id_}\n    name: "{name}"\n' + pts('shore', d['shore'], 4, '    ') + pts('frame', d['frame'], 4, '    ') + pts('soundings', d['soundings'], 3, '    ')
H = json.load(open(f'{HERE}/heads.json')) if os.path.exists(f'{HERE}/heads.json') else {}
MODEL = "the land model's shore (Copernicus GLO-30)"; ENC = "the encyclopaedia (en, read 2027-01-01)"
for f, fits, hs in (
    ('ceuta', [('ceuta.json', {'*': MODEL})], [('ceuta-bay', "Ceuta's bay, from the cove of Benítez to the Acho", 'ceuta'), ('ceuta-south-bay', "the bay south of Ceuta, from Zarra Point to the Acho's south cape", 'ceutas')]),
    ('tangier', [('tangier.json', {'*': MODEL})], [('tangier-road', "Tangier's road, from under the town's walls along the beach", 'tangier')]),
    ('gibraltar-algeciras', [('tofa.json', {'*': MODEL})], [('algeciras-water', "the water before Algeciras, from the Almirante's point to San García, with the Green Island", 'alg')]),
    ('gibraltar', [('gib.json', {'*': ENC, 'Europa, the south end': MODEL}), ('gibe.json', {'*': MODEL})], [('gibraltar-rock', "the Rock all round: the head of the bay, the two moles, Europa, Catalan Bay and the neck's east beach", 'rock')])):
    head = open(f'{HERE}/head-{f}.yaml', encoding='utf-8').read()
    open(f'{out}/{f}.yaml', 'w', encoding='utf-8').write(head + controls(fits) + 'sounded:\n' + "".join(harbour(*h) for h in hs)); print(f, os.path.getsize(f'{out}/{f}.yaml'))
