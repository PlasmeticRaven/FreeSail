#!/usr/bin/env python3
"""Types a player's orders at the game's own console, in a pty, and keeps what it said.

    play.py start NAME -- CONSOLE ARGS...   start a game and leave it running
    play.py say NAME 'an order' ...         type at it, print what came back
    play.py run FILE                        play a kept case again from its first line
    play.py stop NAME

NAME.play holds the console's arguments on its first line, then each line typed.
NAME.out (in $PLAY_OUT) is the whole transcript. Nothing of the game is imported here.
The prompt is known to be ready when it has been quiet, and `where am I` style readings
are typed as a player would; the clock is held and moved by the console's own `tick N`.
"""
import os, pty, select, sys, time, signal, resource
OUT = os.environ.get("PLAY_OUT", "/tmp/freesail-play")
KEEP = os.path.dirname(os.path.abspath(__file__))
SAVES = os.environ.get("PLAY_SAVES", f"{OUT}/saves")  # what @SAVES@ in a .play stands for
def spawn(args):
    pid, fd = pty.fork()
    if pid == 0:
        resource.setrlimit(resource.RLIMIT_AS, (4 << 30, 4 << 30))
        os.environ["TERM"] = "dumb"; os.environ["COLUMNS"] = "400"
        os.execvp("python3", ["python3", "-m", "freesail.ui.console", *args])
    return pid, fd
def cpu(pid):
    try: f = open(f"/proc/{pid}/stat").read().rsplit(")", 1)[1].split(); return int(f[11]) + int(f[12])
    except OSError: return -1
def settle(pid, fd, log, quiet=0.5, limit=3600):
    """Read until nothing is said and the game is not working (its processor time still)."""
    t0 = last = time.time(); buf = b""; c = cpu(pid); tc = t0
    while time.time() - t0 < limit:
        r, _, _ = select.select([fd], [], [], 0.1)
        if r:
            try: d = os.read(fd, 65536)
            except OSError: break
            if not d: break
            buf += d; log.write(d); log.flush(); last = time.time()
        if time.time() - tc > 0.4:
            n = cpu(pid)
            if n - c > 6: last = time.time()
            c, tc = n, time.time()
        if time.time() - last > quiet: break
    return buf.decode(errors="replace").replace("\r", "")
def start(name, args):
    os.makedirs(OUT, exist_ok=True)
    fifo = f"{OUT}/{name}.in"
    if os.path.exists(fifo): os.unlink(fifo)
    os.mkfifo(fifo)
    keep = f"{KEEP}/{name}.play"; open(keep, "w").write(" ".join(args) + "\n")
    if os.fork(): return
    os.setsid()
    dn = os.open(os.devnull, os.O_RDWR); [os.dup2(dn, i) for i in (0, 1, 2)]
    signal.alarm(4 * 3600)
    log = open(f"{OUT}/{name}.out", "wb"); pid, fd = spawn(args)
    settle(pid, fd, log, 2.0); open(f"{OUT}/{name}.ready", "w").close()
    while True:
        with open(fifo) as f: lines = f.read().split("\n")
        for l in filter(None, lines):
            if l == "\x04": os.kill(pid, 9); os._exit(0)
            open(keep, "a").write(l + "\n")
            os.write(fd, l.encode() + b"\n"); settle(pid, fd, log)
        open(f"{OUT}/{name}.ready", "w").close()
def wait(name, limit=3600):
    t = time.time()
    while not os.path.exists(f"{OUT}/{name}.ready") and time.time() - t < limit: time.sleep(0.1)
cmd = sys.argv[1]
if cmd == "start":
    r = f"{OUT}/{sys.argv[2]}.ready"
    if os.path.exists(r): os.unlink(r)
    start(sys.argv[2], sys.argv[4:]); time.sleep(.3); wait(sys.argv[2]); print(open(f"{OUT}/{sys.argv[2]}.out").read())
elif cmd == "say":
    n = sys.argv[2]; r = f"{OUT}/{n}.ready"; at = os.path.getsize(f"{OUT}/{n}.out"); os.unlink(r)
    with open(f"{OUT}/{n}.in", "w") as f: f.write("\n".join(sys.argv[3:]) + "\n")
    wait(n); f = open(f"{OUT}/{n}.out", "rb"); f.seek(at); print(f.read().decode(errors="replace").replace("\r", ""))
elif cmd == "stop":
    with open(f"{OUT}/{sys.argv[2]}.in", "w") as f: f.write("\x04\n")
elif cmd == "run":
    os.makedirs(SAVES, exist_ok=True); L = open(sys.argv[2]).read().replace("@SAVES@", SAVES).splitlines(); pid, fd = spawn(L[0].split()); log = open(os.devnull, "wb")
    print(settle(pid, fd, log, 2.0))
    for l in L[1:]: os.write(fd, l.encode() + b"\n"); print(settle(pid, fd, log), flush=True)
    os.kill(pid, 9)
