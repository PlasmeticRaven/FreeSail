"""M3's own figure: from let go to her anchor, put to far detail on the way in. argv: hour wind old|new"""
import sys
sys.path.insert(0, "tests")
if sys.argv[3] == "old": import shim221tip  # noqa
import test_prize_home as T
h, wind = int(sys.argv[1]), float(sys.argv[2])
w, prize = T._the_captor_stands_out(h, wind)
let_go = next((e.tick for e in w.log if e.kind == "squadron.parted"), None)
slept = None
for i in range(240):
    w.run(60)
    if slept is None and not prize.awake: slept = w.clock.tick
    if T._rides_in_the_road(w, prize) if not prize.vessel.done else False:
        if prize.vessel.plan and prize.vessel.plan[0][0] == "anchor" or prize.at_anchor: break
hm = lambda t: "-" if t is None else f"{h + t // 3600:02d}:{t % 3600 // 60:02d}"
print(sys.argv[1:], "let go", hm(let_go), "far", hm(slept), "anchored", hm(w.clock.tick), "minutes", (w.clock.tick - (let_go or 180)) // 60, "plan", prize.vessel.plan[:2], flush=True)
