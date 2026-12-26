import sys, os; sys.path.insert(0, os.getcwd())
src = open("/scratch/keep/clog2.py").read().split("for m in range(1, to + 1):")[0]
exec(src)
for m in range(1, to + 1):
    w.run(60)
    if m >= fr:
        c = w.captain; q = seen.get("p"); nav = w.navigation; h = nav.account_now()
        print(m, "leg", c.leg_i, [(l.kind, l.words, l.reached_nm, l.position and (round(l.position.lat_deg, 4), round(l.position.lon_deg, 4))) for l in c.legs], "dist", [round(c._distance_by_account(l) or -1, 2) for l in c.legs], "stops", c._stops_at(c.legs[c.leg_i], q) if c.leg_i < len(c.legs) else None, "room5", c._room_ahead(q, 300), "acct", (round(h.lat_deg, 4), round(h.lon_deg, 4)), "true", (round(w.position.lat_deg, 4), round(w.position.lon_deg, 4)))
    if w.ground.aground: break
