# every game of save31.py on both trees, two trees at a time, and whether they say the same
import concurrent.futures as cf
import os
import subprocess

S = "SCRATCH"
GAMES = {
    "spithead": ["send the boat ashore for the prices"],
    "convoy-six": ["make the signal: the convoy to close round the commodore"],
    "mahon": ["send the boat ashore for the prices"],
    "strait": [],
    "boat-between": [],
    "m5c-b-harpy-tick602100": [],
    "m8a-captain-let-go-on-a-visit": [],
    "pre-75-bilander-eight-boat-called": [],
    "m5c-c-37d-officer-tick5400": [],
}


def one(job):
    tree, game = job
    env = {**os.environ, "PYTHONHASHSEED": "0"}
    got = subprocess.run(
        [f"{S}/v311b/bin/python", f"{S}/save31.py", game, f"{S}/out31/k-d-{tree}-{game}", *GAMES[game]],
        cwd=f"{S}/{tree}", env=env, capture_output=True, text=True, timeout=1500,
    )
    text = got.stdout + got.stderr
    with open(f"{S}/out31/k-{tree}-{game}.txt", "w") as f:
        f.write(text)
    return job, text


with cf.ThreadPoolExecutor(4) as pool:
    said = dict(pool.map(one, [(t, g) for g in GAMES for t in ("g0", "g1")]))
for g in GAMES:
    a, b = said["g0", g].splitlines(), said["g1", g].splitlines()
    print("SAME" if a == b else "DIFFERENT", g, len(a), "lines;", (b or ["nothing"])[-1][:120])
    for x, y in list(zip(a, b)):
        if x != y:
            print("   trunk", x[:260], "\n   hash ", y[:260])
            break
    for line in b:
        if "| boat |" in line or "same on" in line or "by checkpoint" in line or "| load |" in line or "| away |" in line:
            print("     ", line[:420])
