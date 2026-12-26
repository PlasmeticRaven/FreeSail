# ruff: noqa
"""A mend tried: who else has her captain's station is asked of every model's own post, aboard her or away. python mend_two.py (in a copy of the tree)"""
p="freesail/agents/harness.py"; s=open(p).read()
a="""        others = [h for h in (getattr(hers, "agents", None) or {}).values() if h is not self]
        if any(h._is_captains and not h.agent.released for h in others):
"""
b="""        from freesail.world.hulls import world_of

        others = [
            h
            for _, h in harnesses_of(world_of(self.world))
            if h is not self and not h.agent.released and own_post(h)[0] == ship and own_post(h)[1].name == CAPTAIN
        ]
        if any(h._is_captains or self.agent.released for h in others):
"""
assert s.count(a)==1; open(p,"w").write(s.replace(a,b))
