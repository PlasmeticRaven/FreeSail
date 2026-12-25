import faulthandler; faulthandler.dump_traceback_later(30,exit=True)
import sys,time; sys.path[:0]=[".","tests"]
import test_ship_gl as T
b=next(gb:=T.chromium()); t=time.time()
pg=b.new_page(); pg.set_content("<p id=status>connected</p>")
how=sys.argv[1]
pg.evaluate("setTimeout(()=>{for(;;);},300)"); time.sleep(.8)
try: pg.wait_for_function("1==1",timeout=3000)
except Exception as e: print("wait ended %.1f"%(time.time()-t),str(e)[:60],flush=True)
print("page_has",T._page_has(pg),"%.1f"%(time.time()-t),flush=True)
pg.close(); print("closed %.1f"%(time.time()-t),flush=True)
b.close(); print("browser closed %.1f"%(time.time()-t),flush=True)
import os; os._exit(0)
