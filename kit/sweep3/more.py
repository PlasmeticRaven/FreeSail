"""more.py PORT.. : the second twelve at a mark that did one ship worse in the first six. Two other hulls in the same three winds at ten in the
morning, and the first two hulls in the same winds at four in the afternoon, another state of the tide. Fixed before any was sailed (25 Dec 20:55)."""
import sys; S='/KIT/sweep3/'
L=[l.split() for l in open(S+'cap-runs.txt')]
for k in sys.argv[1:]:
    R=[l for l in L if l[1]==k]; W=sorted({l[4] for l in R}); at=R[0][7]; assert len(W)==3
    for w in W:
        for ship,h in (('topsail-schooner','10'),('seventy-four','10'),('merchant-brig','16'),('frigate-36','16')): print('in',k,R[0][2],ship,w,h,'14',at)
