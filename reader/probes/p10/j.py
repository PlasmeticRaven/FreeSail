import sys,os; sys.path[:0]=[".","tools"]
import audit_chart as A
c=A.load_chart(A.CHART_NAME)
for w in A.load_waters():
    g=A.water_way(c,w); print(w.get("id",w.get("name")),round(g[0],2) if g else None)
