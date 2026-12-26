# ruff: noqa
"""A mend tried: a ship woken whose far body is under way has weighed: any anchor down is weighed in the state, as `laid_at_her_anchor` weighs one out of reach. python mend45.py (in a copy of the tree)"""
p="freesail/world/crews.py"; s=open(p).read(); a="        laid_at_her_anchor(crew)\n    return crew\n"; assert s.count(a)==1
open(p,"w").write(s.replace(a,"""        laid_at_her_anchor(crew)
    else:
        from freesail.ship.parts import AnchorState, ground_tackle
        from freesail.world.command import _weighed_out_of_reach

        tackle = ground_tackle(crew.ship)
        _weighed_out_of_reach(
            [a for a in (tackle.anchors if tackle else ()) if a.state is AnchorState.DOWN]
        )
    return crew
"""))
