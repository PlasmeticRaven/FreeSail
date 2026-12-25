# ruff: noqa
"""A word of his own captain's to an officer when both are aboard another ship: the least mend, tried in a copy. python trial_mend32.py <copy>
The visitor at the prompt is marked with the ship he is captain of; and his word is heard by a station of that ship as his captain's."""
import sys
d=sys.argv[1]
def sub(f,o,n):
    p=f"{d}/{f}"; s=open(p).read(); assert s.count(o)==1,(f,s.count(o)); open(p,"w").write(s.replace(o,n))
sub("freesail/orders/stations.py",'''    return {"station": "a visitor", "words": who, "place": place_words(place), "place_id": place}
''','''    said = {"station": "a visitor", "words": who, "place": place_words(place), "place_id": place}
    if home is not None and getattr(getattr(home, "people", None), "captain", None) is visitor:
        said["captain_of"] = hull_name(home)  # to a station of hers he speaks as her captain
    return said
''')
sub("freesail/world/reports.py",'''    if speaker is not None and speaker.get("station") != "captain":
        return leave.Change((), ())
''','''    hers = str((speaker or {}).get("captain_of") or "").lower()
    name = str(getattr(getattr(agent, "station", None), "name", "") or "").lower()
    if hers and f", of the {hers}, aboard the " in name:
        return _his_word(ship, agent, words)  # his own captain's, though both are visitors here
    if speaker is not None and speaker.get("station") != "captain":
        return leave.Change((), ())
''')
