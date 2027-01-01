# ruff: noqa
"""The pilot's way in with the wind S and W, at seven hours of the tide: where she grounds, before the pilot's word of the berth or after the order to come to an anchor. argv: ship out"""
import sys; A=sys.argv[1:]; sys.argv=["x"]; exec(open(sys.path[0]+"/sail.py").read().split('if __name__')[0])
with open(A[1],"a") as f:
    for frm in ("south","east"):
        for wd in ("S","W"):
            for h in ((6,30),(7,30),(8,30),(9,30),(10,30),(12,30),(13,30)):
                r=one("pilot",A[0],frm,wd,h); f.write(json.dumps({"game":[A[0],frm,wd,h],"how":r["how"],"min":r["min"],"rock":r["near_rock_km"],"carrick":r["carrick"],"berth":"this is the berth" in str(r["said"]),"text":r["text"][:110]})+"\n"); f.flush()
