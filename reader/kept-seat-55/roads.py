# ruff: noqa
"""The captain's taking back while nobody sits there, and the reseating: one game by the three roads? python roads.py"""
from held import *
w,world,h=scene("the captain takes the deck"); world.run(30); p=w.tmp/"after.json"; K.replay.save_to_file(world,p)
for r in K.ROADS: g=K._opened(p,r); print("  ",r,g.log.digest()==world.log.digest(),w.held(g.agents[K.OFFICER]))
