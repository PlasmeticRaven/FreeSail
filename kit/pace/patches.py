"""Costs taken out in memory, to size them (never in a tree): each answers once and for all what the scene answers every tick."""
def _his(w):
    from freesail.world import knowledge as k
    v = k.players_hull_id(w); k.players_hull_id = lambda world: v
def _officers(w):
    from freesail.world import reports as r
    r._officer_held = lambda world: False
def _reports(w):
    from freesail.world import reports as r
    f = r.tick
    r.tick = lambda world: None
def _held(w):
    from freesail.core import fault as f
    v = f.held_now(w); f.held_now = lambda world: v
def his(w): _his(w)
def officers(w): _officers(w)
def reports(w): _reports(w)
def held(w): _held(w)
def both(w): _his(w); _officers(w)
def most(w): _his(w); _reports(w); _held(w)
