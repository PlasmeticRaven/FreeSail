"""The frigate under her own captain in upon a port, a spread of winds and hours: where each ended. spread.py PORT ; sails and prints."""
import os,sys,re; sys.path.insert(0,os.getcwd()); sys.path.insert(0,"reader/play")
import port as P, fight as F
from pathlib import Path
from freesail.world.geo import bearing_and_distance as bd
GR={"mahon":("ma-s",[(200,13,"07:00"),(170,12,"09:00"),(140,12,"08:00"),(220,10,"06:00"),(200,13,"11:00"),(170,15,"06:00"),(110,12,"08:00"),(250,12,"07:00"),(200,9,"08:00"),(185,14,"12:00")],[(39.75,4.45),(39.80,4.50)]),
"palma":("pa-s",[(200,12,"08:00"),(230,12,"07:00"),(170,14,"10:00"),(250,10,"06:00"),(140,12,"08:00")],[(39.30,2.55)]),
"falmouth":("fa-e",[(100,12,"08:00"),(180,12,"06:00"),(225,14,"06:00"),(90,14,"11:00"),(160,10,"07:00"),(200,15,"09:00"),(135,12,"05:00"),(250,12,"10:00")],[(49.95,-4.90)]),
"plymouth":("pl-sw",[(225,14,"06:00"),(200,12,"08:00"),(180,14,"10:00"),(250,12,"07:00"),(160,12,"06:00"),(215,10,"12:00")],[(50.17,-4.35)])}
sc,ws,sts=GR[sys.argv[1]]; part=sys.argv[2] if len(sys.argv)>2 else ""
i=0
for st in sts:
    for frm,kn,at in ws:
        i+=1
        if part and i%2!=int(part): continue
        port,w0,_,_,_,_=P.SC[sc]; k=f"s{sys.argv[1]}{i}"; P.SC[k]=(port,w0,st,frm,kn,at); Path(f"reader/play/p-{k}.yaml").write_text(P.yaml(k)); w=F.begin("p-"+k); end="at sea"; h=w.own
        while w.clock.tick<5.5*3600:
            w.run(600); ks={e.kind for e in h.log}
            if "ship.anchored" in ks or "ship.aground" in ks or "ship.lost" in ks: break
        w.run(3600); e=next((e for e in h.log if e.kind in("ship.anchored","ship.aground","ship.lost")),None); last=[x for x in h.log if x.kind in("ship.anchored","ship.aground","ship.lost","port.pilot_berth")][-1:]
        n={k2:sum(1 for x in h.log if x.kind==k2) for k2 in("reckoning.fix","sounding")}; st1=[x.text for x in h.log if x.kind=="captain.state"][-1][:60]
        print(f"{sys.argv[1]} {i:2} wind {frm} {kn} at {at} {st} | {(e.kind+' '+str(e.tick)+' '+e.text[:75]) if e else 'at sea'} | pilot {'aboard' if any(x.kind=='port.pilot_aboard' for x in h.log) else 'none'} berth {'given' if any(x.kind=='port.pilot_berth' for x in h.log) else '-'} | {n} | then {st1}"); sys.stdout.flush()
