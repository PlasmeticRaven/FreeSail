import sys, os, runpy
sys.path[:0]=[os.getcwd(), os.getcwd()+"/tests"]; sys.argv=sys.argv[1:]
import reach_plugin
runpy.run_path(sys.argv[0], run_name="__main__")
print("reach", reach_plugin.n)
