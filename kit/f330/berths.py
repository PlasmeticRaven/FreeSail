import re,os,collections,statistics as st
D="/home/user/wt-h2/docs/references/pilots/"
B=[("white-1835-sailing-directions-english-channel-ocr.txt","White 1835"),("faden-1793-le-petit-neptune-francois-ocr.txt","Faden 1793"),("imray-1874-sailing-directions-english-channel-ocr.txt","Imray 1874"),("purdy-1826-new-sailing-directions-mediterranean-ocr.txt","Purdy 1826"),("norie-1831-new-piloting-directions-mediterranean-ocr.txt","Norie 1831"),("moore-1799-the-new-practical-navigator-ocr.txt","Moore 1799")]
CAB=185.0
num={"half a":.5,"a quarter of a":.25,"quarter of a":.25,"a":1,"one":1,"an":1,"a full":1,"full a":1,"a good":1,"one or two":1.5,"1 or 2":1.5,"a cable or two":1.5,"two":2,"two or three":2.5,"2 or 3":2.5,"three":3,"three or four":3.5,"3 or 4":3.5,"four":4,"1":1,"2":2,"3":3,"1 1/2":1.5,"1½":1.5,"a third of a":.33,"three quarters of a":.75,"two thirds of a":.67}
N="|".join(sorted(map(re.escape,num),key=len,reverse=True))
pat=re.compile(r"(?:berth|birth)(?: to it| of it)?\s+(?:of|at least(?: of)?|not less than|of at least|of not less than|of about|of full|of more than)\s+(?:about |at least |full |nearly |more than )?("+N+r")\s*(cables?|mile|league|ship)[^\w]*(?:s'?|')?\s*(?:length)?",re.I)
allv=[]
for f,n in B:
    t=re.sub(r"-\s*\n\s*","",open(D+f,encoding="utf-8",errors="replace").read()); t=re.sub(r"\s+"," ",t)
    v=[]
    for m in pat.finditer(t):
        a=num[m.group(1).lower()]; u=m.group(2).lower()
        me=a*(CAB if u.startswith("cable") else 1852 if u=="mile" else 5556 if u=="league" else 45); v.append(me); allv.append(me)
        ctx=t[max(0,m.start()-110):m.end()+40]
        print("%-11s %5.0f m | %s"%(n,me,ctx))
    allb=len(re.findall(r"\b(?:good|wide|proper|small|sufficient|large|great) (?:berth|birth)",t,re.I))
    print("== %s: %d berths with a figure, %d 'a good berth' and the like\n"%(n,len(v),allb))
c=collections.Counter(round(x) for x in allv); print(sorted(c.items())); print("median",st.median(allv),"n",len(allv),"at or under a cable",sum(x<=186 for x in allv))
