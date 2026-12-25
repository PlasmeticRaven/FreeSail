"""rebuild.py ROOT STAGE PUTBACK.. : one batch of the depth sweep over the named 352, without the marks put back."""
import sys,os,re,runpy,subprocess
sys.path.insert(0,'/KIT/sweep3')
root,stage,back=sys.argv[1],sys.argv[2],set(sys.argv[3:]); D='/KIT/'
import mover; real=mover.move; got={}
def load(n):
    mover.move=lambda r,M: got.update(M); a=sys.argv; sys.argv=['x',root]; runpy.run_path(D+f'sweep3/batch{n}.py',run_name='__main__'); sys.argv=a; r=dict(got); got.clear(); return r
B={n:load(n) for n in '123'}; mover.move=real
assert back<=set().union(*B.values()),back
M={k:v for k,v in B[stage].items() if k not in back}
def rd(f): return open(root+'/'+f,encoding='utf-8').read()
def wr(f,s): open(root+'/'+f+'.n','w',encoding='utf-8').write(s); os.replace(root+'/'+f+'.n',root+'/'+f)
def sub(f,o,n):
    s=rd(f); assert s.count(o)==1,(f,o[:80],s.count(o)); wr(f,s.replace(o,n))
mover.move(root,M)
WAITS="the mark waits for how a captain comes to an anchor (carried fault 418)"
P='tests/test_ports.py'; line=lambda k: f'    "{k}": "the depth sweep",\n'
if stage=='1':
    for k in ('collo','san-sebastian-de-la-gomera'):
        if k in M: sub(P,line(k),'')
        else: sub(P,line(k),f'    "{k}": "{WAITS}",\n')
    sub(P,line('morlaix'),f'    "morlaix": "{WAITS}",\n')
    sub(P,line('santa-cruz-de-tenerife'),'    "santa-cruz-de-tenerife": "a steep bank, whose ground is to be drawn (carried fault 415)",\n')
    off=[n for k,n in (('collo','Collo'),('san-sebastian-de-la-gomera','San Sebastian de la Gomera')) if k in M]
    o="# faults 99 and 339); rivers and harbours as shallow as that; and roads whose marks go with the\n# depth sweep (carried fault 359's share of the chart).\n"
    n="# faults 99 and 339); rivers and harbours as shallow as that; a bank that the chart has not as its\n# pilot has (carried fault 415); and a mark that waits (carried fault 418).\n"+("# "+" and ".join(off)+" came off with the depth sweep.\n" if off else "")
    sub(P,o,n)
    src=open(D+'sweep3/t1126.py').read(); T=src.split("T='''")[1].split("'''")[0]
    wait=sorted((back&set(B['1']))|{'rochefort'}); togo=sorted(list(B['2'])+list(B['3']))
    body="".join(f'    "{k}": "{WAITS}",\n' for k in wait)+"".join(line(k) for k in togo)
    s=rd(P); assert '7_1126' not in s; wr(P,s.rstrip('\n')+'\n'+T.replace('@@SWEEP@@',body))
else:
    s=rd(P)
    for k in B[stage]: assert s.count(line(k))==1,k; s=s.replace(line(k),f'    "{k}": "{WAITS}",\n' if k in back else '')
    if stage=='3':
        o="# it. The depth sweep's come off with their batches.\n"; assert s.count(o)==1; s=s.replace(o,"# it.\n"); assert '"the depth sweep"' not in s
    wr(P,s)
K='tests/test_known_truths.py'; A='tests/test_laid_afloat.py'; C='tests/test_chart.py'; I='tests/test_islands.py'; U='tools/audit_chart_known.yaml'
def audit(key,n):
    s=rd(U); L=re.split(r'(?m)^(?=- key: )',s); k=[i for i,x in enumerate(L) if x.startswith(f'- key: {key}\n')]; assert len(k)==n,(key,len(k))
    # a block's tail may hold the next section's comment: keep it
    for i in reversed(k):
        m=re.search(r'(?m)^(?!  |- key)',L[i]); tail=L[i][m.start():] if m else ''; L[i]=tail
    wr(U,''.join(L))
E={
'dunkirk':[(K,'((51.0619, 2.3691), "Dunkirk")','((51.0636, 2.3574), "Dunkirk")')],
'la-goletta':[(K,'            (36.826, 10.34),\n','            (36.8138, 10.3407),\n'),(K,"    road = (36.826, 10.34)  # features/tunis-coast.yaml's `tunis-road`","    road = (36.8138, 10.3407)  # features/tunis-coast.yaml's `tunis-road`")],
'maddalena':[(K,"AGINCOURT_SOUND = (41.1870, 9.3790)  # features/ligurian-sea.yaml's `agincourt-sound`\n","# the middle of Agincourt Sound: features/ligurian-sea.yaml's `agincourt-sound` till package 147's\n# depth sweep, whose mark for one ship's anchorage lies 480 m to the west-north-west\nAGINCOURT_SOUND = (41.1870, 9.3790)\n"),
  ('data/scenarios/agincourt-sound.yaml',"# Agincourt Sound (features/ligurian-sea.yaml's `agincourt-sound`)","# Agincourt Sound (features/ligurian-sea.yaml's `agincourt-sound` till package 147's depth sweep, which has the mark 480 m to the west-north-west)")],
'naples':[(K,"NAPLES_ROAD = (40.8289, 14.2638)","NAPLES_ROAD = (40.8279, 14.2633)")],
'carloforte':[(K,'(39.04, 8.30), (39.138, 8.3198)]','(39.04, 8.30), (39.1317, 8.3317)]')],
'st-peter-port':[(C,'GUERNSEY_GREAT_ROAD = Position(49.4570, -2.5215)','GUERNSEY_GREAT_ROAD = Position(49.4579, -2.5161)')],
'le-palais':[(C,'    assert 8 * units.FATHOM * 0.5 < whole.depth_at(Position(47.357, -3.142)) < 15 * units.FATHOM','    assert 8 * units.FATHOM < whole.depth_at(Position(47.3629, -3.1369)) < 15 * units.FATHOM')],
'lagos':[(C,'whole.depth_at(Position(37.092, -8.655)) > 10.0','whole.depth_at(Position(37.0876, -8.6504)) > 10.0')],
'angra':[(I,'ANGRA_ROAD = {"lat_deg": 38.6440, "lon_deg": -27.2160}','ANGRA_ROAD = {"lat_deg": 38.6399, "lon_deg": -27.2123}')],
}
for p in M:
    for f,o,n in E.get(p,[]): sub(f,o,n)
if 'la-goletta' in M: audit('f-shallow:la-goletta',1)
if 'gaeta' in M: audit('f-depth:gaeta:anchorage',1); audit('f-depth:gaeta:outer_road',1)
if 'la-rochelle' in M:
    sub(A,'    "la-rochelle": (("seventy-four", "sixty-four", "three-decker"), ()),\n',"    # package 147, the depth sweep: the road in Faden's five to eight fathoms, 480 m west. Before,\n    # in three, the 64, the 74 and the three-decker were moved\n    \"la-rochelle\": ((), ()),\n")
    sub(A,'# and 62 before; the three-decker there, 12 and 8 before\nBERTH_COUNTS = {"at the mark": 268, "moved": 48, "refused": 6}\nTHREE_DECKER_COUNTS = {"at the mark": 13, "moved": 7, "refused": 3}\n',
        "# and 62 before; the three-decker there, 12 and 8 before\n# and since La Rochelle's road stands in Faden's water (the depth sweep), its 64 and 74, 268 and 48\n# before; the three-decker there, 13 and 7 before\n"+'BERTH_COUNTS = {"at the mark": 270, "moved": 46, "refused": 6}\nTHREE_DECKER_COUNTS = {"at the mark": 14, "moved": 6, "refused": 3}\n')
print('stage',stage,'moved',sorted(M),'put back',sorted(back&set(B[stage])))
