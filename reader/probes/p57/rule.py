"""The rule at each pattern's own length beside the pattern; and the people's weight against the file's."""
import sys; sys.path.insert(0,"tools")
import gen_ships as g
print("stem           depth draught weight mast lug : pattern -> rule")
for r in g.BOAT_PATTERNS:
    q=g.boat_by_rule(r[1],r[3],r[7]); print(r[0]," ".join(f"{r[k]}->{q[k]}" for k in (4,5,6,8,9)), f"weight {100*(q[6]/r[6]-1):+.0f}%")
