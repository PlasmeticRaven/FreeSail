# what each wording is taken for, at the director's station and at an officer's
from lib import *
W="""a sail within hail|a ship within hail|a ship comes within hail|the brig comes within hail|a sail in hailing distance|within hailing distance|she is in hailing distance|a ship at hailing distance|hailing range|a ship in hail|close enough to hail|near enough to hail|a ship near enough to be hailed|when we can hail her|when she can be hailed|we close to hail|a ship to hail|a stranger comes up to hail|the chase within hail|a far ship hails|a far ship hails another|two far ships hail each other|a hail from a far ship|a hail from far off|a hail from the far side|a ship passing hails|a ship going past hails us|a hail as she goes past|the last hail|a hail from the ship we left|a lost ship hails|a hail from a ship leaving port|the Endeavour hails|a hail at last|a hail on the weather bow|a ship opens a hail|the frigate opens with a hail|a hail ends the silence|the hail is made over the water|out of hailing distance|out of hail|beyond hail|she leaves hailing distance|a hail unanswered|a hail goes unanswered|the hails stop|the hailing is over|a hail missed|a hail declined|a hail avoided|the hail dies away|the hailing finished|too distant to hail|too far to hail|a hail withdrawn|a hail unreturned|the brig drops out of hail|the brig draws away from hail|hailing given up|a hail of shot|a hailstorm|a hail squall|hail falls|the hail clears|a hail or out of hail|the hail is answered|our hail is answered""".split('|')
w=load(make()); dh=director(w,"a watch"); oh=told_officer(w); w.run(1)
for u in W:
    out=[]
    for h in(dh,oh):
        try: s=h.stand_by(u)
        except Exception as e: s='EXC '+repr(e)[:80]
        ok=str(s).startswith('Standing by'); ev=[getattr(p,'event',None) or getattr(p,'words','') for p in (getattr(h.agent.stand_by,'parts',None) or [h.agent.stand_by])] if ok else ''
        out.append(f"{ev[0] if ok else 'refused'}")
    print(f'{u:44} {out[0]:28} {out[1]}')
