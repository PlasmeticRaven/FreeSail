"""An evening's play by the game's own console, in a pty: evening.py PLAYFILE > OUT, run from a worktree's top with the python of the venv first on the PATH. The play file's first line is the console's arguments; then each line typed. Uses play.py's hands; imports nothing of the game."""
import os,sys,importlib.util
p=os.path.join(os.path.dirname(os.path.abspath(__file__)),'play.py'); sys.argv=['play.py','run',sys.argv[1]]; exec(open(p).read())
