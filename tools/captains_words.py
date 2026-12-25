"""What captains have said in the kept playtests, and what each word gave leave for.

    python tools/captains_words.py            what today's reading gives and the file does not, and
                                              the other way about
    python tools/captains_words.py --write    the file written as today's reading has it

`tests/captains_words.json` holds, under "gives", every word told an officer in the saves of
`docs/playtests` that gave leave, once for each ship, with the orders it gave leave for as
`world.leave` reads it; and under "after", an order told, a word after it, and whether the order
still stands. The second were asked first of f6335e53, whose reading was another, and are its
answers but where one was judged wrong (`docs/dev/TuningNotes.md`); they are written by hand. The
tests fail where a sentence gives less than it did, or a later word ends more or less
(`tests/test_knowledge.py`): the lists of words the reading goes by are where it is brittle, and a
sentence that was leave yesterday is to be leave today, or to have been taken out of this file by
someone who read it.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections.abc import Iterator
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
KEPT = ROOT / "tests" / "captains_words.json"
_TOLD = re.compile(
    r"\s*tell (?:the )?(?:officer|lieutenant|mate)(?: of the watch)?\s*[,:]?\s+(.*)", re.I | re.S
)


def told() -> Iterator[tuple[str, str]]:
    """(the ship's file, the captain's words) of every save kept, the player's and a model's."""
    for path in sorted((ROOT / "docs" / "playtests").rglob("*.json")):
        try:
            save = json.loads(path.read_text(encoding="utf-8"))
        except ValueError:
            continue
        if not isinstance(save, dict) or "inputs" not in save:
            continue
        ship = str((save.get("ship_ref") or {}).get("path") or "")
        said = [
            e["order"]
            for e in save["inputs"]
            if isinstance(e, dict)
            and isinstance(e.get("order"), str)
            and str(e.get("actor")) in ("captain", "None")
        ]
        for block in save.get("agents") or []:
            station = block.get("station")
            name = station.get("name") if isinstance(station, dict) else station
            if name == "captain":
                for turn in block.get("transcript") or []:
                    for call in (turn.get("reply") or {}).get("calls") or []:
                        said.append(str((call.get("args") or {}).get("text") or ""))
        for text in said:
            m = _TOLD.match(text)
            if m and (ROOT / ship).is_file():
                yield ship, " ".join(m.group(1).split())


def given(rows: Any) -> dict[str, dict[str, list[str]]]:
    """What each word gives leave for, by the ship it was said aboard."""
    from freesail.api.session import make_world
    from freesail.orders.vocabulary import load_vocabulary
    from freesail.world import leave

    vocab, ships, out = load_vocabulary(), {}, {}
    for ship, words in rows:
        if ship not in ships:
            ships[ship] = make_world(7, ROOT / ship).ship
        if words not in out.setdefault(ship, {}):
            heard = leave.orders_in(ships[ship], vocab, words)
            out[ship][words] = [h.text for h in heard if h is not None and h.gives]
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("--write", action="store_true")
    args = ap.parse_args()
    now = given(told())
    if args.write:
        body = {s: {w: g for w, g in sorted(rows.items()) if g} for s, rows in sorted(now.items())}
        kept = json.loads(KEPT.read_text(encoding="utf-8")) | {"gives": body}
        gives = json.dumps({"gives": kept["gives"]}, ensure_ascii=False, indent=1)[:-2]
        rows = ",\n".join("  " + json.dumps(r, ensure_ascii=False) for r in kept["after"])
        KEPT.write_text(f'{gives},\n "after": [\n{rows}\n ]\n}}\n', encoding="utf-8", newline="\n")
        print(f"{sum(len(r) for r in body.values())} words of {sum(len(r) for r in now.values())}")
        return 0
    was = json.loads(KEPT.read_text(encoding="utf-8"))["gives"]
    differs = 0
    for ship, rows in now.items():
        for words, gives in rows.items():
            before = was.get(ship, {}).get(words, [])
            if gives != before:
                differs += 1
                print(f"{ship}: {words}\n    was  {before}\n    now  {gives}")
    print(f"{differs} differ")
    return 1 if differs else 0


if __name__ == "__main__":
    raise SystemExit(main())
