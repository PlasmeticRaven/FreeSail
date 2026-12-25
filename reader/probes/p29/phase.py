# test_a_page_slow_to_draw_keeps_to_the_present[plain] with its hold at eight moments of a drawing: does it pass, and when is the held moment drawn?  phase.py
import sys,time; sys.path[:0]=['.','tests']
import test_page_present as T, pathlib
from test_ship_gl import chromium, held_game
b=chromium(); br=next(b); g=held_game(pathlib.Path(sys.argv[1])); game=next(g); base=T.RUN_S; print('RUN_S',base,'ON_ITS_WAY',T.ON_ITS_WAY)
real=T.lateness; seen={}
def lateness(sent,ran): seen['held']=(min(t for t,n in sent if n==sent[-1][1]),sent[-1][1]); seen['drew']=None; return real(sent,ran)
T.lateness=lateness; op=T.open_page
def open_page(*a,**k):
    pg=op(*a,**k); ev=pg.evaluate
    def evaluate(x,*r):
        o=ev(x,*r)
        if x=='window.__drawn': seen['drawn']=o
        return o
    pg.evaluate=evaluate; return pg
T.open_page=open_page
for k in range(8):
    T.RUN_S=base+k*0.19; seen.clear()
    try: T.test_a_page_slow_to_draw_keeps_to_the_present(br,game,'?view=svg','ShipView',1500); ok='passes'
    except AssertionError as e: ok='FAILS '+' '.join(str(e).split())[:60]
    t,n=seen['held']; print(k,ok,'the held moment drawn, ms after the hold:',[round(x[0]-t) for x in sorted(seen['drawn']) if x[1]==n],flush=True)
