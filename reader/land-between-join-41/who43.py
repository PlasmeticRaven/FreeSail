import json
for d,ts in (('merchant',(18060,103740)),('intent',(19500,22200)),('cruise',())):
    try: b=json.load(open(f'out43/gm-{d}.json'))
    except OSError: continue
    for t in ts or [e[0] for e in b['log'] if 'over the land' in e[3]]:
        print('##',d,t); [print('   ',e[0],e[1],e[3][:200]) for e in b['log'] if t-6000<e[0]<=t+900 and e[1].startswith('lookout') and any(k in e[3] for k in('cutter','pilot','over the land','shut in','The sail'))][-8:]
