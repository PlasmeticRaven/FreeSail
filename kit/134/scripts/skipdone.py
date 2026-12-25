"""The rest of a run cut by the container's stop: what passed in the first part is not run again."""
import os, re
done=set()
for line in open(os.environ["PART1"], errors="replace"):
    m=re.match(r"\[gw\d+\] \[ *\d+%\] (PASSED|XFAIL) (\S.*?)\s*$", line)
    if m: done.add(re.sub(r"@[^@\]]*$","",m.group(2)))
def pytest_collection_modifyitems(config, items):
    keep=[i for i in items if re.sub(r"@[^@\]]*$","",i.nodeid) not in done]
    config.hook.pytest_deselected(items=[i for i in items if i not in keep]); items[:]=keep
