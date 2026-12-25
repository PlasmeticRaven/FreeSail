import re, pathlib
def sub(path, old, new, n=1):
    p = pathlib.Path(path); t = p.read_text(encoding="utf-8")
    assert t.count(old) == n, (path, t.count(old), old[:60])
    p.write_text(t.replace(old, new), encoding="utf-8")

sub("freesail/world/ports.py", '''    def find(self, words: str) -> Port | None:
        key = " ".join(str(words).lower().split()).removeprefix("the ")
        for port in self.ports.values():
            if key in (port.id, port.name.lower()):
                return port
        return None
''', '''    def find(self, words: str) -> Port | None:
        """The port of that name or that id, read as the chart reads its own names
        (`chart.name_key`): the case, the accents, the punctuation and a leading `the`
        disregarded in the words and in the port's name alike (carried fault 341: struck off
        the words alone, `the Goletta, the road of Tunis` was the name of no port)."""
        key = name_key(words)
        if not key:
            return None
        for port in self.ports.values():
            if key in _port_keys(port.id, port.name):
                return port
        return None
''')
