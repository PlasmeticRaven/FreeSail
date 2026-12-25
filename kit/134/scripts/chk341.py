import sys; sys.path[:0]=[".","tests","/scratch"]
import find341 as F, test_business as T
w=T.world_with(None); v=T._trader_in_brest(w); w.ports.ports["falmouth"].name="the Goletta, the road of Tunis"; w.run(120)
w.ports.find("the goletta the road of tunis"); w.ports.ports["falmouth"].name="Hull via Goole"
v=T._trader_in_brest.__wrapped__(w) if hasattr(T._trader_in_brest,"__wrapped__") else None
print(F.table())
