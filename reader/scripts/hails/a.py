from lib import *
W="""a hail|hailed|hail|for a hail|the next hail|until hailed|a hail or a watch|a sail spoken|we are hailed|a ship hails|until a ship hails|a ship hails us|the player hails a ship|the player's hail|when the captain hails a ship|an officer hails a ship|the officer of the watch hails a ship|a hail made|a hail is made|a hail heard|a hail to another ship|a hail to a ship|another ship is hailed|a ship is hailed|any hail|the hail|a hail answered|a notable event|my hail|the captain's hail|the officer's hail|a ship hails another|one ship hails another|any ship hails any other|the Amazon hails a ship|the player hails the Nancy|the Nancy is hailed|the Nancy hails|a hail between ships|a hail from the player|a hail from any ship|a hail from the Amazon|a hail or a word|a hail or 10 minutes|a hail or an hour|a hail or eight bells|a hail or a sail sighted|a hail made or heard|a hail is made or heard|the player hails or is hailed|a hail, or a watch|a hail or the player hails a ship|a ship is spoken|the player speaks a ship|speaking a ship|someone hails|anyone hails|hailing|a vessel is hailed|the player's ship hails|a hail by the player or the officer|the trumpet|a hail by trumpet|a hail within 10 minutes|a hail before eight bells|the next hail or a watch|until the next hail|a ship within hail|the lookout hails the deck|a hail to the Nancy|a word|a watch|an hour|a comet""".split("|")
ck={k:make(k) for k in("crewed","far")}
for u in W:
    out=[]
    for which in("crewed","far"):
        w=load(ck[which]); told_officer(w); w.run(1); dh=director(w,u)
        st=dh.agent.standing_by; note=''
        rs=[json.dumps(r,default=str) for r in results(dh)]
        note=next((r for r in rs if 'tanding by' in r or 'stand' in r.lower() and 'until' in r),rs[-1] if rs else '')[:400]
        d=driver(w); rec=[]
        for who,t in(("player",HAIL),("officer","tell the officer of the watch speak that brig, if you please")):
            if not dh.agent.standing_by and st: 
                try: again(w,dh,u)
                except AssertionError: pass
            at=w.clock.tick; n=len(w.log); d.submit(t); w.run(3)
            made=any(e.kind=="hail.made" for e in list(w.log)[n:])
            wk=woke(dh,at); shown=json.dumps(wk,default=str)
            rec.append(f"{who[0]}:{'WOKE' if wk else 'slept'}{'' if made else '(no hail!)'}{' full' if wk and 'what ship is that?' in shown and 'Nancy' in shown else ''}")
        out.append(which+' '+' '.join(rec))
    print(f"{u!r:42} {'TAKEN' if st else 'refused'} | {' | '.join(out)}"); print('      ',note[:230])
