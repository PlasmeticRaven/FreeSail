p='freesail/world/things.py'; s=open(p).read()
a='''    own = str(getattr(getattr(world, "own", None), "id", "") or "")
    if not own:
        return True
    if thing.keeper:'''
assert a in s
s=s.replace(a,'''    hull = getattr(world, "own", None)
    own = str(getattr(hull, "id", "") or "")
    own = str(getattr(hull, "__dict__", {}).get("boat_of") or own)  # in her boat: her ship's
    if not own:
        return True
    if thing.keeper:''',1); open(p,'w').write(s)
p='freesail/world/people.py'; s=open(p).read()
a='''        old_home = str(getattr(person, "home", "") or "")
        self.remove(person)
'''
assert a in s
s=s.replace(a,'''        from freesail.world.things import _keeps

        old_home = str(getattr(person, "home", "") or "")
        his = [t for t in self.things if _keeps(t, person)]
        self.remove(person)
''',1)
a='''        person.home = hull_id
        self.company(hull_id).append(person)
'''
assert a in s
s=s.replace(a,a+'''        for t in his:  # what he keeps goes with him, by his id and his ship as they are now
            t.keeper, t.keeper_home = person.id, hull_id
''',1); open(p,'w').write(s)
