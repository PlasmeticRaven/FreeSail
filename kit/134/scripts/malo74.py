import sys,os; sys.path[:0]=[os.getcwd()]
s=open("/scratch/malofix.py").read().split("SS.make_world=make_world")[0]
exec(compile(s,"fix","exec")); SS.make_world=make_world
t=open("/scratch/maloacc.py").read()
t=t.replace('if e.kind in("order.accepted","port.pilot_berth","ship.anchored","ship.brought_up","evolution.failed","ship.aground","evolution.belayed") and ("nchor" in e.text or "berth" in e.text or "round" in e.text)','if e.kind in("evolution.failed","ship.aground","evolution.belayed","captain.plan","lead") or "nchor" in e.text or "berth" in e.text or "fathom" in e.text and e.kind.startswith("evolution")')
exec(compile(t,"acc","exec"))
