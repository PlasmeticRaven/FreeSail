p='/scratch/inport/docs/design/Report-CarriedFault170.md'
t=open(p,encoding='utf-8').read()
def r(a,b):
    global t
    assert t.count(a)==1,(t.count(a),a[:60]); t=t.replace(a,b)
r("**The shipped scenarios,** six hours each, on this code: all 49 are the same whole as with section 5's guards, log for log and place for place, so 48 are the trunk's and `blockade.yaml` moves as section 5 says. To 48 hours the Amazon's log in it is still the trunk's, 2,349 lines with one digest (`5ae3d851847556ec`). The 17 regatta courses were not sailed again: no guard acted in any of them, and what is new here is asked only where one does.",
"**The shipped scenarios,** six hours each, on db92082d beside the new trunk: 48 of the 49 are the trunk's whole, log for log and place for place at every hour. `blockade.yaml` moves as section 5 says and by as much: the Naiad and the Nimble are a fifth of a mile astern of the trunk's at four, six and twelve hours, and an eighth of a mile from them at 48. The Amazon's log and her place in it are the trunk's at every hour to the 48th. It is 2,353 lines with one digest on both trees (`18cf3af6f4d33259`); section 5's figures of it (2,349, `5ae3d851847556ec`) are of the earlier trunk. The 17 regatta courses were not sailed again: no guard acted in any of them, and what is new here is asked only where one does.")
r("`test_hull_smack`: 212 pass, none fails.","`test_hull_smack`: 213 pass on db92082d, none fails (212 at 1d4322cf).")
open(p,'w',encoding='utf-8').write(t)
