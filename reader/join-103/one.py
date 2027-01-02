# ruff: noqa
"""One game of chase.py, her own log and orders between two ticks. argv: seed g t0 t1"""
import sys
g0, TA, TB = map(int, sys.argv[2:5]); src = open(__file__.rsplit("/", 1)[0] + "/chase.py").read(); src = src.replace("for g in range(n):", "for g in [g0]:").replace('    got.append(', '    for e in L:\n        if TA <= e.tick <= TB and not e.kind.startswith(("people", "deck.", "watch")): print("  ", e.tick, e.kind, e.text[:260])\n    got.append(').replace("i in range(135)", "i in range(TB // 60 + 1)")
sys.argv = ["x", sys.argv[1], "1", "/dev/null"]; exec(compile(src, "chase", "exec"))
