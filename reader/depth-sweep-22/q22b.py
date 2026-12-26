# one more trial of the seven roads worse in the eighteen: three ships, three winds, at 13:00 and 19:00, old and new
exec(open('q22.py').read().split("q=[]")[0]); q=[]
for k in 'girgenti san-fiorenzo naples lagos reggio st-peter-port tarifa'.split():
    at=R[k][0][7]; d=R[k][0][2]
    for s in('merchant-brig','frigate-36','topsail-schooner'):
        for w in sorted({l[4] for l in R[k]}):
            for h in('13','19'):
                for t in('b22','w22'): q.append(job(t,['in',k,d,s,w,h,'14',at]).replace('out22/cap-','out22/more-'))
open(S+'/l28','w').write('\n'.join(q)+'\n'); print(len(q))
