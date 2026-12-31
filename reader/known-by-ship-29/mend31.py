p='freesail/world/things.py'; s=open(p).read()
s=s.replace('def of_this_ship(world: Any, thing: Thing) -> bool:','def of_this_ship(world: Any, thing: Thing, person: Any = None) -> bool:',1)
a='''    if thing.keeper:
        home = str(getattr(thing, "keeper_home", "") or "")
        return not home or home == own
    return str(thing.hull or own) == own
'''
assert a in s
s=s.replace(a,'''    # his own ship's too, for one out of her: in her boat, or on another's deck
    known = {own, str(getattr(person, "home", "") or "")}
    if thing.keeper:
        home = str(getattr(thing, "keeper_home", "") or "")
        return not home or home in known
    return str(thing.hull or own) in known
''',1); open(p,'w').write(s)
p='freesail/orders/free.py'; s=open(p).read(); a='TH.of_this_ship(world, t)]'; assert a in s
open(p,'w').write(s.replace(a,'TH.of_this_ship(world, t, person)]',1))
