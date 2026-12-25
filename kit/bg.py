"""bg.py LOG CMD.. : CMD in a session of its own, Ctrl-C heard again (a shell's '&' leaves it ignored, and tests of a stopped process then fail)."""
import os,signal,subprocess,sys
for s in (signal.SIGINT,signal.SIGQUIT,signal.SIGHUP): signal.signal(s,signal.SIG_DFL)
p=subprocess.Popen(sys.argv[2:],stdin=subprocess.DEVNULL,stdout=open(sys.argv[1],'w'),stderr=subprocess.STDOUT,start_new_session=True); print(p.pid)
