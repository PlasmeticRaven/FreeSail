from playwright.sync_api import sync_playwright as p
import sys; sys.path[:0]=[".","tests"]
import tests.test_ship_gl as T
b=next(g:=T.chromium()); pg=b.new_page(); print(pg.evaluate("()=>{const g=document.createElement('canvas').getContext('webgl2'),e=g.getExtension('WEBGL_debug_renderer_info');return g.getParameter(e?e.UNMASKED_RENDERER_WEBGL:g.RENDERER)}"),flush=True)
import os; os._exit(0)
