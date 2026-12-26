#!/usr/bin/env python3
"""Types a case's script at the game's own console through a pty and keeps what it prints.

    python3 reader/play/play.py reader/play/case01.txt [> transcript]

The script's first line is `#! ` and the console's arguments. Every other line is typed as it
stands and the next one waits for the prompt to come back; a line beginning `##` is my own note.
The game is only typed at: nothing here imports it."""
import os, pty, re, select, sys, time, subprocess, tempfile, shutil

def main(path):
    lines = open(path, encoding="utf-8").read().splitlines()
    args = lines[0][2:].split()
    tmp = tempfile.mkdtemp(prefix="fsplay")
    m, s = pty.openpty()
    import termios
    a = termios.tcgetattr(s); a[3] &= ~termios.ECHO; termios.tcsetattr(s, termios.TCSANOW, a)
    env = dict(os.environ, HOME=tmp, TERM="dumb", COLUMNS="250", PYTHONUNBUFFERED="1")
    cmd = "ulimit -v 6000000; exec timeout 1500 python3 -m freesail.ui.console " + " ".join(
        "'%s'" % x for x in args + ["--saves", tmp + "/saves"])
    p = subprocess.Popen(["bash", "-c", cmd], stdin=s, stdout=s, stderr=s, env=env, close_fds=True)
    os.close(s)
    def read(quiet, limit=400):
        buf, t0 = b"", time.time()
        while time.time() - t0 < limit:
            r, _, _ = select.select([m], [], [], quiet)
            if r:
                try: d = os.read(m, 65536)
                except OSError: return buf, True
                if not d: return buf, True
                buf += d
            elif MARK.search(buf[-200:]) : return buf, False
            elif p.poll() is not None: return buf, True
        return buf + b"\n[[play.py: no prompt after %ds]]" % limit, False
    MARK = re.compile(rb"> ?$")
    out, dead = read(0.25, 60)
    print(out.decode("utf-8", "replace").replace("\r", ""), flush=True)
    for l in lines[1:]:
        if dead: print("[[the console has ended]]"); break
        if not l.strip(): continue
        if l.startswith("##"): print("\n" + l, flush=True); continue
        os.write(m, l.replace("$TMP", tmp).encode() + b"\n")
        out, dead = read(0.12)
        print("\n>>> " + l + "\n" + out.decode("utf-8", "replace").replace("\r", "").rstrip("> \n"), flush=True)
    p.terminate(); shutil.rmtree(tmp, ignore_errors=True)
main(sys.argv[1])
