# Opens a save by the game's own loader (replay) on the tree given and writes the replayed log as text.
# Run: python -P -E -B replay_log.py <tree> <save.json> <outdir>. Reads the save; writes text in outdir only.
import sys, time, os, traceback
tree, src, out = sys.argv[1], sys.argv[2], sys.argv[3]
sys.path.insert(0, tree)
os.makedirs(out, exist_ok=True)
status = os.path.join(out, "replay-status.txt")
def say(s):
    with open(status, "a", encoding="utf-8") as f: f.write(time.strftime("%H:%M:%S ") + s + "\n")
try:
    from freesail.core import replay
    from freesail.api.session import ship_factory
    import freesail
    say(f"tree {tree}; freesail from {freesail.__file__}")
    data = replay.load_file(src)
    end = int(data["end_tick"]); t0 = time.time(); last = [0]
    def on_tick(world):
        t = int(world.clock.tick)
        if t - last[0] >= 10000:
            last[0] = t; say(f"tick {t} of {end} after {time.time()-t0:.0f} s")
        return False
    world = replay.replay(data, ship_factory, on_tick=on_tick)
    say(f"replayed to tick {world.clock.tick} in {time.time()-t0:.0f} s")
    n = 0
    with open(os.path.join(out, "replay-log.txt"), "w", encoding="utf-8") as f:
        for e in world.log:
            f.write(f"[{e.tick:>7}] {getattr(e.severity, 'name', e.severity)} {e.kind} ({e.actor}): {e.text}\n"); n += 1
    say(f"log lines written: {n}")
    try:
        words = replay.parting_words(data, world, None)
        say("PARTING WORDS: " + (" || ".join(words) if words else "(none: the loader says no parting)"))
    except Exception as e:
        say("parting_words failed: " + repr(e)[:500])
    say("DONE")
except BaseException as e:
    say("FAILED: " + repr(e)[:800]); say(traceback.format_exc()[-3000:])
