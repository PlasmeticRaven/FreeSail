import re
S="/tmp/claude-0/s/216819874483/scratchpad/"
R={}
for f in ("r374v4.olddone","r374v5.txt","K6.road.clean"):
    for l in open(S+f):
        m=re.match(r"(\w+) \[(\w*)\] (\S+) (\S+) wind (\d+) from \d+ \| orders to anchor (\d+) refused (\d+) \| lay to for want of ground (\d+) \| minutes falsely at anchor (\d+) \| held at minute, miles from the road (None|\((\d+), ([\d.]+)\)) \| end (.*?) (True|False) ([\d.]+) aground (\w+)",l)
        assert m,l
        R[(m[3],"frigate" if "frigate" in m[4] else "schooner",m[2],m[1])]=dict(wind=int(m[5]),o=int(m[6]),r=int(m[7]),lay=int(m[8]),false=int(m[9]),held=(m[11],m[12]) if m[11] else None,end=m[13],anch=m[14],dist=m[15],ag=m[16])
NAMES={"tarifa":"Tarifa","gibraltar":"Gibraltar","orotava":"Orotava","ceuta":"Ceuta","funchal":"Funchal","ustica":"Ustica","syracuse":"Syracuse","ponta-delgada":"Ponta Delgada","valletta":"Valletta","messina":"Messina","ajaccio":"Ajaccio","lipari":"Lipari","santa-cruz-de-tenerife":"Santa Cruz de Tenerife","genoa":"Genoa"}
keys=sorted({k[:3] for k in R},key=lambda k:(k[1]=="frigate",k[2]=="fair",k[0]))
def held(d):
    if d["held"]: return f"minute {d['held'][0]}, {d['held'][1]} miles"
    return "not in the five hours"
to=tn=fo=fn=ro=rn=0
for k in keys:
    a,b=R.get((*k,"olay2")),R.get((*k,"frz"))
    if not a or not b: print("MISSING",k); continue
    assert a["wind"]==b["wind"]
    to+=a["o"];tn+=b["o"];ro+=a["r"];rn+=b["r"];fo+=a["false"];fn+=b["false"]
    w={"":"foul","fair":"fair"}.get(k[2],k[2]+"°")
    print(f"| {NAMES[k[0]]} | {k[1]} | {w} | {a['o']} ({a['r']}) | {b['o']} ({b['r']}) | {a['false']} | {b['false']} | {held(a)}{', aground' if a['ag']=='True' else ''} | {held(b)}{', aground' if b['ag']=='True' else ''} |")
print(len(keys),"runs; old orders",to,"refused",ro,"false",fo,"| new",tn,rn,fn)
