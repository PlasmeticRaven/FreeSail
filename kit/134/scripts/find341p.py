"""pytest plugin: the observer's table for each worker, a line a test"""
import json, os
import find341 as F
OUT = os.environ.get("FIND341_OUT", "/scratch/find341_kt")
def pytest_runtest_logfinish(nodeid, location):
    if F.DIFF or F.PASSED:
        with open(f"{OUT}.{os.getpid()}.txt", "a") as f: f.write(json.dumps([nodeid, F.table()], ensure_ascii=False) + "\n")
        F.DIFF.clear(); F.PASSED.clear()
