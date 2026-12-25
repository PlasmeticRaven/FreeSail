# the twelve ships' picture, timed as the pace test does it, five times; the page's own time beside the whole.  twelve.py
import sys,time,io,contextlib; sys.path[:0]=['.','tests']
import test_ship_gl_ships as T, test_picture_gl as G
rows=[]; p0=G._paint
def paint(*a,**k):
    t=time.perf_counter(); r=p0(*a,**k); rows.append((round(time.perf_counter()-t,2),round((r[1]['gl'] or {}).get('total_ms',0)/1000,2))); return r
G._paint=paint
for _ in range(2):
    try: T.test_a_models_picture_with_twelve_ships_comes_well_within_the_tools_wait(); ok='passes'
    except AssertionError as e: ok='FAILS '+str(e)[:80]
    print(ok,rows); rows.clear()
