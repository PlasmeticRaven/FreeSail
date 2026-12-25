import sys
root,mode=sys.argv[1:3]; p=root+'/tests/test_ports.py'; s=open(p,encoding='utf-8').read()
B2="alderney bizerta dunkirk ivica la-goletta la-rochelle le-havre maddalena porto-farina st-pauls-bay tabarka".split()
B3="almeria angra carloforte gaeta girgenti horta lagos le-palais leghorn licata naples reggio san-fiorenzo st-peter-port tangier tarifa trapani".split()
T='''

# The anchorages whose mark has less water than its own figure, by more than a fathom and more than
# a quarter of the figure, each with the reason. Where the ground is wrong (modern works, a river
# or a bay that has silted, a harbour that the grid has too shoal) to move the mark would only hide
# it. The depth sweep's come off with their batches.
SHORT_OF_ITS_FIGURE = {
    "augusta": "the ground is to be drawn (carried fault 415)",
    "bona": "the ground is to be drawn (carried fault 415)",
    "cagliari": "the ground is to be drawn (carried fault 415)",
    "civita-vecchia": "the modern port",
    "djidjelli": "the modern moles",
    "genoa": "the modern port",
    "oran": "the modern port at Mers el Kebir",
    "palma": "the modern port",
    "paimboeuf": "a river that has silted",
    "santander": "a bay that has silted",
    "stora": "the grid has the cove shoaler than its pilot",
    "syracuse": "the grid has the harbour shoaler than its pilot",
    "terranova": "the grid has the gulf shoaler than its pilot",
    "falmouth": "the figure is the middle of the pilot's range (and carried fault 305)",
    "poole": "the figure is the middle of the pilot's range",
    "calais": "the figure is by judgement, no pilot read giving one",
    "dover": "the figure is by judgement, no pilot read giving one",
    "downs": "the figure is by judgement, no pilot read giving one",
    "gibraltar": "the figure is by judgement, no pilot read giving one",
    "las-palmas": "the figure is by judgement, no pilot read giving one",
    "mgarr": "seven and a half fathoms for ten, the very edge: the figure is to come down",
@@SWEEP@@}


def test_truth_7_1126_a_ports_anchorage_has_the_water_of_its_own_figure_but_those_named():
    """A mark for an anchorage bears a depth, its pilot's, which the player reads and by which a
    captain lets go. Many stood in half of it (package 147, the depth sweep), where a brig floated
    and nothing said so. So at the mark of each port's anchorage the chart's water is not less than
    its figure by both more than a fathom and more than a quarter of the figure; the ports where it
    is are named with the reason. The list is exact: a port that is mended is taken off."""
    from freesail.world.chart import load_chart
    from freesail.world.ports import load_port, port_files

    chart = load_chart("atlantic-east")
    read, short = 0, {}
    for key, path in port_files().items():
        spot = load_port(path, chart).anchorage
        figure = chart.feature(spot.feature_id).depth_fathoms if spot.feature_id else None
        if figure is None:
            continue
        read += 1
        water = chart.depth_at(spot.position) / units.FATHOM
        if figure - water > max(1.0, figure / 4):
            short[key] = (figure, round(water, 1))
    assert read == 124
    assert set(short) == set(SHORT_OF_ITS_FIGURE), (
        "short and not named:",
        {k: v for k, v in short.items() if k not in SHORT_OF_ITS_FIGURE},
        "named and not short, take it off:",
        sorted(set(SHORT_OF_ITS_FIGURE) - set(short)),
    )
'''
line=lambda k: f'    "{k}": "the depth sweep",\n'
if mode=="1":
    assert "7_1126" not in s; s=s.rstrip("\n")+"\n"+T.replace("@@SWEEP@@","".join(line(k) for k in sorted(B2+B3)))
else:
    for k in (B2 if mode=="2" else B3): assert s.count(line(k))==1,k; s=s.replace(line(k),"")
    if mode=="3":
        o="# it. The depth sweep's come off with their batches.\n"; assert s.count(o)==1; s=s.replace(o,"# it.\n")
import os; open(p+'.n','w',encoding='utf-8').write(s); os.replace(p+'.n',p)
