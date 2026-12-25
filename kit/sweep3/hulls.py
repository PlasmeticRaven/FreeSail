"""hulls.py ROOT PORT.. : of the 21 hull files, how many float on their whole circle at the anchorage's mark; and the greatest that does, with the least within 150 m."""
import sys,os; root,*A=sys.argv[1:]; sys.path.insert(0,root); os.chdir(root)
import tests.test_laid_afloat as T; from pathlib import Path
from freesail.world import regimes; from freesail.world.chart import load_chart; from freesail.world.tide import load_tide
from freesail.world.geo import destination as dp
c=load_chart("atlantic-east"); t=load_tide(); F={Path(f).stem:regimes.figures_of_file(f) for f in T.RIGS}
for k in A:
    m=T._port(k).anchorage.position; ok=[s for s in sorted(F,key=lambda s:F[s].draught_m) if regimes.floats_on_her_circle(c,t,m,F[s])]
    least=min((c.depth_at(dp(m,b,r)) or -9) for r in range(0,151,10) for b in range(0,360,10))
    print(f"{k:28s} {c.depth_at(m)/1.8288:5.1f} fm, least 150 m {least:5.1f} m, floats {len(ok):2d} of {len(F)}: brig {'merchant-brig' in ok} frigate {'frigate-36' in ok} 74 {'seventy-four' in ok} 3d {'three-decker' in ok}")
