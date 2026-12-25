import sys; sys.path[:0]=[".","tests"]
import time,os,shutil,pathlib,tempfile
import tests.test_painter as TP
from freesail.ui import painter as M
d=pathlib.Path(tempfile.mkdtemp())/"client"; shutil.copytree(M.CLIENT_DIR,d)
assert "3000" in TP.STUB_PAINTER_JS; (d/"painter.js").write_text(TP.STUB_PAINTER_JS.replace("3000","78000"))
c=M.Chromium(d); print(c.draw({"view":"ok"},5.0)); t=time.time(); print(c.draw({"view":"loop"},10.0),flush=True)
for at in (15,40,58,61,65,72,80,81):
    time.sleep(max(0,at-(time.time()-t))); print("%.0f s"%(time.time()-t),str(c.draw({"view":"ok"},5.0))[:150],flush=True)
os._exit(0)
