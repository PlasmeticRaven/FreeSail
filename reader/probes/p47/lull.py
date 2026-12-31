"""NOTE-roll-period: does the drawn roll grow and die away. The frigate, trunk and new, three seas' draws, twenty minutes: the roll's height taken as the greatest angle in each 12 s."""
import re,sys
src=open(__file__.replace("lull","period")).read()
i=src.index("                for k in pg:\n"); j=src.index("    b.close()")
src=src[:i]+'''                for k in pg:
                    o=[]
                    for q in rows:
                        r=q[k]["r"]; e=[max(map(abs,r[a:a+240])) for a in range(0,24000,20) if a+240<=24000]; M=max(e); lo=[x<M/3 for x in e]
                        up=sum(1 for a in range(1,len(e)) if e[a-1]<.6*M<=e[a]); run=m=0
                        for x in lo: run=run+1 if x else 0; m=max(m,run)
                        o.append(f"most {M:.2f}, middle {st.median(e):.2f}, least {min(e):.2f}; {up} groups, one each {1200/max(up,1):.0f} s; under a third {100*sum(lo)/len(lo):.0f}% of the time, longest {m+11 if m else 0} s")
                    print("   ",k," | ".join(o),flush=True)
'''+src[j:]
src=src.replace('for ship in ("frigate-36","seventy-four","brig","cutter")','for ship in ("frigate-36",)')
exec(compile(src,"lull","exec"))
