#!/usr/bin/env python3
"""Shortens a transcript for reading: view.py out/caseNN.log [lines kept after each tick]"""
import re, sys
keep = int(sys.argv[2]) if len(sys.argv) > 2 else 8
noise = re.compile(r"Leeway|The glass on|Hands |aloft|Belayed|Not done|eef|\d bells?\.|^\S* .*\) +Set |Settled|raced|earing|bearing N|Hauled|Piped|rimm|Man the|hands to|Steady|Bend on|gust|Clear away|Cast off|ending NE")
blocks, cur = [], None
for l in open(sys.argv[1], encoding="utf-8"):
    l = l.rstrip("\n")
    if l.startswith(">>> "): cur = [l]; blocks.append(cur)
    elif l.startswith("## "): blocks.append([l]); cur = None
    elif cur is not None and l.strip() and l != cur[0][4:]: cur.append(l)
for b in blocks:
    print(b[0]); rest = b[1:]
    if b[0].startswith(">>> tick"):
        rest = [x for x in rest if not noise.search(x) or x.startswith("!")]; n = len(rest)
        if n > keep: rest = rest[:keep] + ["   .. %d more" % (n - keep)]
    for x in rest:
        x = re.sub(r"(Mr Harvey, master).*?(Sergeant Stewart)", r"\1..\2", x) if "The people: Captain" in x else x
        print(x[:700])
