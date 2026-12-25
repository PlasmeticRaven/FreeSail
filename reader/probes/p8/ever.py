import sys; sys.path[:0]=[".","tests"]
import time,os,shutil,pathlib,tempfile
import tests.test_painter as TP, inspect
from freesail.ui import painter as M
src=inspect.getsource(TP); print("stub",len(TP.STUB_PAINTER_JS))
d=pathlib.Path(tempfile.mkdtemp())/"client"; shutil.copytree(M.CLIENT_DIR,d)
(d/"painter.js").write_text(TP.STUB_PAINTER_JS.replace("3000","1e12"))
c=M.Chromium(d); t=time.time()
print(c.draw({"view":"loop"},1.0))
for i in range(5): time.sleep(8); a=time.time(); print("%.0f s"%(time.time()-t),str(c.draw({"view":"ok"},5.0))[:90],flush=True)
a=time.time(); c.close(); print("close took %.1f s, thread alive %s"%(time.time()-a,c._thread.is_alive()),flush=True); os._exit(0)
