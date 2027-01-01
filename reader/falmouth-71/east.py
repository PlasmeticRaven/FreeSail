# ruff: noqa
"""The pilot's way in from the east alone, five winds from SE to W by S, at eight hours. argv: ship out"""
import sys; A=sys.argv[1:]; sys.argv=["x"]; exec(open(sys.path[0]+"/sail.py").read().split('if __name__')[0])
WINDS.update({"SE":135.,"SSE":157.5,"SSW":202.5,"SW2":225.})
with open(A[1],"a") as f:
    for wd in ("SE","SSE","SSW","SW2"):
        for h in ((6,30),(7,30),(8,30),(9,30),(10,30),(11,30),(12,30),(13,30)):
            r=one("pilot",A[0],"east",wd,h); f.write(json.dumps({"game":[A[0],"east",wd,h],"how":r["how"],"min":r["min"],"rock":r["near_rock_km"],"carrick":r["carrick"],"berth":"this is the berth" in str(r["said"]),"text":r["text"][:110]})+"\n"); f.flush()
