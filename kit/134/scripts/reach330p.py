"""pytest plugin: the observer of reach330.py, its asker the test in hand; each worker writes its own table."""
import json, os, sys
import pytest
sys.path.insert(0, "/scratch")
import reach330 as R
@pytest.hookimpl(tryfirst=True)
def pytest_runtest_setup(item): R.W["now"] = item.nodeid
def pytest_sessionfinish(session):
    w = os.environ.get("PYTEST_XDIST_WORKER", "main")
    json.dump(R.table(), open(f"{os.environ['REACH_OUT']}_{w}.json", "w"))
