"""The models of the marks and the dangers (package 155): how each kind is composed of plain solids
(`viewer_marks.Model`), and which entry of the chart is drawn by which, with the particulars its own
words give. `viewer_marks` says what is in sight, serves it and explains the whole.

The tables name entries by their ids. Each form, colour and count is the entry's own words' or its
source's; the proportions within a form, and a form where the words give only "a light", are
judgement, in the building of that coast and time. An entry in no table is drawn as its plain kind:
a light a round tower, a castle a square one, and so for the rest (`compose`).
"""

from __future__ import annotations

import math
from typing import Any

TAU = 2.0 * math.pi
ROOT2 = math.sqrt(2.0)


def _ring(r: float, n: int, off: float = 0.0) -> list[tuple[float, float]]:
    return [
        (r * math.cos(TAU * (i + off) / n), r * math.sin(TAU * (i + off) / n)) for i in range(n)
    ]


def _oblong(a: float, b: float, at=(0.0, 0.0)) -> list[tuple[float, float]]:
    x, y = at
    return [
        (x - a / 2, y - b / 2),
        (x + a / 2, y - b / 2),
        (x + a / 2, y + b / 2),
        (x - a / 2, y + b / 2),
    ]


# ---------------------------------------------------------------------------
# Lights
# ---------------------------------------------------------------------------


def smeaton(m: Any, s: Any) -> None:
    """Smeaton's tower: the trunk of an oak in stone, broad at its foot and drawn in as it rises,
    the cornice and its balcony, the lantern of eight sides and its ball, on a rock the sea is
    always at."""
    head = 3.2
    m.crag("redrock", (17, 11), 0.0, head, "low", turn=0.5, wet=1.9, n=22)
    m.crag("redrock", (7, 5), 0.0, 1.6, "low", at=(-22, 9), wet=1.6, seed=3)
    m.crag("redrock", (6, 4), 0.0, 1.1, "low", at=(15, -17), wet=1.1, seed=5)
    m.surf((18, 12), turn=0.5)
    m.surf((8, 6), at=(-22, 9), seed=2)
    z, top = head - 1.2, m.top
    cornice = top - 2.9
    k = (cornice - z) / 16.0
    trunk = [
        (4.3, 0),
        (3.75, 1.2),
        (3.35, 3),
        (3.05, 5),
        (2.8, 7.5),
        (2.6, 10),
        (2.45, 13),
        (2.4, 15),
    ]
    m.turned(
        "granite",
        [(r, z + h * k) for r, h in trunk] + [(2.9, cornice - 0.3), (2.9, cornice), (0, cornice)],
        20,
    )
    if m.fine:
        for i, h in enumerate((4, 7, 10, 13)):
            m.slit(3.02 - 0.05 * h, z + h * k, i * TAU / 4, 0.5, 0.8)
        m.rail(2.75, cornice)
    m.lantern(top, 1.55, dome="copper")
    m.light(top)


def _trunk(m, plan, c, r0, r1, z0, z1, at=(0.0, 0.0), band="", stages=1) -> None:
    """A tower's shaft, round, square or of eight sides, in so many stages, each set in a little,
    with its cornice."""
    n = {"round": 18, "square": 4, "octagon": 8}[plan]
    k, turn = (ROOT2, math.pi / 4) if plan == "square" else (1.0, math.pi / 8)
    prof, r = [], r0
    step = (r0 - r1) / (2 * stages - 1)
    for i in range(stages):
        a, b = z0 + (z1 - z0) * i / stages, z0 + (z1 - z0) * (i + 1) / stages
        prof += [(r * k, a), ((r - step) * k, b - 0.5)]
        prof += [((r - step + 0.45) * k, b - 0.4), ((r - step + 0.45) * k, b)]
        r -= 2 * step
    m.turned(c, prof + [(0.0, z1)], n, at, turn)
    if band:
        mid = z0 + 0.55 * (z1 - z0)
        rb = r0 + (r1 - r0) * 0.55 + 0.1
        m.turned(band, [(rb * k, mid), (rb * k, mid + 0.12 * (z1 - z0))], n, at, turn)
    for i in range(3):
        h = z0 + (z1 - z0) * (0.25 + 0.25 * i)
        m.slit(r0 + (r1 - r0) * (0.3 + 0.25 * i), h, 0.0 if i % 2 else math.pi, 0.7, 1.3, at)


def tower_light(
    m: Any,
    s: Any,
    plan: str = "round",
    c: str = "",
    r: float = 3.4,
    stages: int = 1,
    tall: float = 24.0,
    least: float = 8.0,
    fire: bool = False,
    every: float = 0.0,
    house: bool = True,
    teeth: bool = False,
    lamp: float = 1.4,
    sea_rock: float = 0.0,
) -> None:
    """A light-house: its tower, its lantern or its open fire, and the keeper's house by it.
    `sea_rock`, how high a rock of its own in the sea it stands on."""
    c = c or m.stone
    if sea_rock:
        m.crag("rock", (22, 15), 0.0, sea_rock, "table", wet=2.5)
        m.crag("rock", (10, 7), 0.0, 0.5 * sea_rock, "ridge", at=(24, 12), wet=2.0, seed=7)
        m.crag("rock", (8, 6), 0.0, 0.35 * sea_rock, "cone", at=(-26, -8), wet=2.0, seed=9)
        m.surf((23, 16))
        z, house = sea_rock - 1.5, False
    else:
        z = m.stand(least, tall, 3.5 * r)
    gallery = m.top - 1.25 * lamp
    _trunk(m, plan, c, r, 0.72 * r, z, gallery, stages=stages)
    if teeth:
        ring = _ring(0.8 * r, 10) if plan != "square" else _oblong(1.7 * r, 1.7 * r)
        m.wall(c, ring, gallery, gallery + 0.9, 0.5, 0.9)
    if fire:
        m.brazier(m.top, 0.9 * lamp)
    else:
        m.lantern(m.top, lamp)
    m.light(m.top, fire=fire, every=every)
    if house:
        m.house(
            (11, 6),
            z,
            max(m.ground, z) + 4.0,
            (0.5, r + 6.0),
            wall="white" if c == "white" else m.stone,
            roof=_roof(m),
        )


def _roof(m: Any) -> str:
    return "tile" if m.stone == "ochre" else "slate"


def several(
    m, s, places, plan="round", c="", r=3.2, tall=22.0, turn=0.0, sea_rock=0.0, fire=False
) -> None:
    """Two lights or three, each in its own tower of one height, and the keepers' house between."""
    c, m.turn = c or m.stone, turn
    if sea_rock:
        m.crag("rock", (42, 26), 0.0, sea_rock, "table", wet=3.0, n=26)
        m.crag("rock", (16, 10), 0.0, 0.7 * sea_rock, "ridge", at=(-55, 12), wet=2.5, seed=4)
        m.crag("rock", (9, 9), 0.0, 0.5 * sea_rock, "cone", at=(56, -14), wet=2.5, seed=6)
        m.surf((44, 28))
        z = sea_rock - 1.5
    else:
        z = m.stand(9.0, tall, 2.0 * r)
    for at in places:
        _trunk(m, plan, c, r, 0.75 * r, z, m.top - 1.8, at)
        m.lantern(m.top, 1.5, at)
        m.light(m.top, at, fire)
    mid = (sum(p[0] for p in places) / len(places), sum(p[1] for p in places) / len(places))
    if math.dist(places[0], places[1]) < 20.0:  # the towers stand together: the house by them
        mid = (mid[0], mid[1] + 3.0 * r + 3.5)
    m.house((14, 7), z, max(z, m.ground) + 4.5, mid, wall=c, roof=_roof(m))


def cordouan(m: Any, s: Any) -> None:
    """Cordouan: the round wall on its flat of rock, Louis de Foix's storeys with their pillars and
    their gallery, and the high cone of 1788 raised on them."""
    m.crag("limestone", (70, 45), 0.0, 2.2, "low", wet=1.9, n=26)
    m.surf((72, 47))
    m.turned(
        "limestone",
        [(20.5, 0.6), (20, 8.0), (20.4, 8.2), (20.4, 9.2), (18.8, 9.2), (18.8, 8.0), (0, 8.0)],
        28,
    )
    m.turned(
        "limestone",
        [
            (11, 8),
            (11, 17),
            (11.8, 17.3),
            (11.8, 18),
            (9.2, 18),
            (9.2, 27),
            (9.9, 27.4),
            (9.9, 28),
            (0, 28),
        ],
        24,
    )
    top = m.top
    m.turned(
        "limestone",
        [(6.6, 28), (4.3, top - 4.2), (5.0, top - 3.6), (5.0, top - 2.9), (0, top - 2.9)],
        20,
    )
    for i in range(12):
        a = TAU * i / 12
        m.slit(11.0, 10.0, a, 1.2, 4.5)
        m.slit(9.2, 20.0, a, 1.0, 3.5)
        if m.fine:
            p = (11.5 * math.cos(a + 0.26), 11.5 * math.sin(a + 0.26))
            m.bar("white", (*p, 8.0), (*p, 17.2), 0.7)
    for i, z in enumerate((34, 41, 48)):
        m.slit(6.5 - 0.085 * (z - 28), z, i * 2.1, 0.8, 1.6)
    m.lantern(top, 2.2)
    m.light(top)


def two_fires(m: Any, s: Any) -> None:
    """Chassiron: a stout round tower with two fires of wood, one above the other."""
    z = m.stand(20.0, 34.0, 9.0)
    low = m.top - 7.0
    _trunk(m, "round", "limestone", 5.2, 4.4, z, low - 1.2)
    m.turned(
        "limestone",
        [(2.6, low - 1.2), (2.3, m.top - 1.4), (2.8, m.top - 1.2), (0, m.top - 1.2)],
        14,
    )
    m.brazier(low, 1.3, (3.1, 0))
    m.brazier(m.top, 1.5)
    m.light(low, (3.6, 0), True)
    m.light(m.top, fire=True)
    m.house((13, 7), z, max(z, m.ground) + 4.5, (0, 14), wall="white", roof="tile")


def genoa(m: Any, s: Any) -> None:
    """The Lanthorn of Genoa: two square storeys of white stone, the upper set in, each under its
    cornice and battlements, the great lantern over all."""
    z = m.stand(50.0, 77.0, 14.0)
    mid, top = z + 0.53 * (m.top - z), m.top - 3.6
    m.square("white", 9.6, 9.0, z, mid)
    m.box("white", (11.0, 11.0), mid, mid + 1.2)
    m.wall("white", _oblong(10.4, 10.4), mid + 1.2, mid + 2.2, 0.6, 1.2)
    m.square("white", 7.0, 6.6, mid, top)
    m.box("white", (8.6, 8.6), top, top + 1.0)
    m.wall("white", _oblong(8.0, 8.0), top + 1.0, top + 1.8, 0.5, 1.0)
    for k in range(5):
        m.slit(4.75, z + 6 + 6.5 * k, 0.0, 0.9, 1.8)
        m.slit(3.45, mid + 5 + 5.5 * k, math.pi / 2, 0.8, 1.6)
    m.lantern(m.top, 2.4, dome="copper")
    m.light(m.top)
    m.prism("granite", _ring(24, 6), min(m.low, 0) - 0.5, z + 5.0, 3.0, "granite")


def stepped_light(m, s, c="white", rock=0.0, teeth=True, tall=50.0) -> None:
    """An old round tower in two storeys, the upper the narrower, each with its battlements: the
    Pisans' of Leghorn."""
    if rock:
        m.crag("rock", (24, 17), 0.0, rock, "low", wet=1.0)
        m.surf((26, 18))
        z = 0.6 * rock
    else:
        z = m.stand(24.0, tall, 10.0)
    mid, top = z + 0.56 * (m.top - z), m.top - 2.4
    for r, a, b in ((6.4, z, mid), (4.2, mid, top)):
        m.turned(c, [(r, a), (0.93 * r, b - 2), (1.12 * r, b - 1), (1.12 * r, b), (0, b)], 18)
        if teeth:
            m.wall(c, _ring(1.06 * r, 12), b, b + 1.0, 0.5, 1.1)
    for k in range(4):
        m.slit(6.1, z + 4 + 6 * k, 1.2 * k, 0.8, 1.6)
    m.lantern(m.top, 1.7)
    m.light(m.top)


def hercules(m: Any, s: Any) -> None:
    """The Tower of Hercules, high and square in its three parts, a small lantern on it; cased in
    its new stone in 1790, the band of the old stair climbing its face."""
    z = m.stand(36.0, 58.0, 16.0)
    top = m.top - 1.6
    a, b = z + 0.68 * (top - z), z + 0.86 * (top - z)
    m.square("granite", 11.6, 11.4, z, a)
    m.box("granite", (12.4, 12.4), a, a + 0.9)
    m.turned("granite", [(4.4, a), (4.2, b), (4.7, b + 0.3), (0, b + 0.6)], 8)
    m.turned("granite", [(2.2, b), (2.0, top), (0, top)], 8)
    if m.fine:
        for i in range(8):
            z0, z1 = z + (a - z) * (i + 0.3) / 8, z + (a - z) * (i + 0.9) / 8
            for side, (p, q) in enumerate(
                (((-5.8, 5.85), (5.8, 5.85)), ((5.85, 5.8), (5.85, -5.8)))
            ):
                up = z0 + (z1 - z0) * side / 2
                m.bar("limestone", (*p, up), (*q, up + (z1 - z0) / 2), 0.7)
        for k in range(5):
            m.slit(5.8, z + 5 + 7 * k, math.pi, 1.0, 2.0)
    m.lantern(m.top, 1.1)
    m.light(m.top)


def fort_light(
    m, s, form="square", size=34.0, plan="round", c="", wall=7.0, at=(0.0, 0.0), rock=""
) -> None:
    """A light on a tower within a fort: the fort's walls about it, its guns to the sea."""
    c = c or m.stone
    z = m.stand(9.0, 32.0, 0.75 * size)
    deck = min(max(m.ground, z) + wall, m.top - 4.0)
    if rock:
        m.crag(
            "rock",
            (0.85 * size, 0.7 * size),
            min(m.low, 0.0),
            max(m.ground, 1.5) + 0.8,
            "table",
            wet=1.0,
        )
        m.surf((0.9 * size, 0.75 * size))
    pts = {
        "square": _oblong(size, 0.8 * size),
        "round": _ring(size / 2, 20),
        "star": bastions(size / 2, 4),
        "octagon": _ring(size / 2, 8, 0.5),
    }[form]
    m.prism(c, pts, z, deck, 1.2, "limestone")
    m.wall(c, pts, deck, deck + 1.3, 0.9, 1.6)
    _trunk(m, plan, c, 2.8, 2.2, deck, m.top - 1.6, at)
    m.lantern(m.top, 1.3, at)
    m.light(m.top, at)


def abbey_light(m: Any, s: Any) -> None:
    """St Matthew's: the light on the square tower of the abbey, its church roofless beside it."""
    z = m.stand(16.0, 30.0, 16.0)
    _trunk(m, "square", "granite", 3.6, 3.3, z, m.top - 1.6)
    m.lantern(m.top, 1.4)
    m.light(m.top)
    roofless(m, z, (8, 9), 44.0, 12.0, 10.0)


def roofless(m: Any, z: float, at, long: float, wide: float, high: float) -> None:
    """A church without its roof: its walls with the sky in the windows, its two gables."""
    x, y = at
    g = max(z, m.ground)
    for side in (-1, 1):
        n = 6
        for i in range(n):
            m.box(
                "granite",
                (0.55 * long / n, 1.0),
                g - 1,
                g + high,
                (x + long * ((i + 0.3) / n - 0.5), y + side * wide / 2),
            )
        m.box("granite", (long, 1.0), g - 1, g + 0.4 * high, (x, y + side * wide / 2))
    for e in (-1, 1):
        at2 = (x + e * long / 2, y)
        m.box("granite", (1.0, wide), g - 1, g + high, at2)
        m.gable("granite", (1.0, wide), g + high, g + 1.5 * high, at2, ends="granite")


def convent_light(m: Any, s: Any, lit: bool = True) -> None:
    """A convent on its cape, a lamp in its tower: long white walls round a court, a church, and a
    square bell-tower."""
    z = m.stand(9.0, 24.0, 22.0)
    _convent(m, z, 40.0, 30.0, min(6.0, 0.45 * (m.top - z)))
    m.square("white", 5.0, 4.8, z, m.top - 1.0, (-14, 10))
    m.gable("tile", (5.6, 5.6), m.top - 1.0, m.top + 1.4, (-14, 10), hip=True)
    m.slit(2.5, m.top - 3.2, math.pi, 1.6, 2.0, (-14, 10))
    if lit:
        m.light(m.top - 2.2, (-16.8, 10))


def mast_light(m: Any, s: Any) -> None:
    """A lantern hoisted on a mast, stayed four ways."""
    z = m.stand(7.0, 12.0, 5.0)
    m.bar("wood", (0, 0, z), (0, 0, m.top + 1.5), 0.35)
    m.bar("wood", (0, 0, m.top + 0.9), (1.2, 0, m.top + 0.9), 0.2)
    for p in _ring(3.5, 4, 0.5):
        m.bar("iron", (*p, max(z, m.ground)), (0, 0, m.top - 1), 0.08)
    m.turned("glass", [(0.35, m.top - 0.5), (0.45, m.top + 0.4), (0, m.top + 0.8)], 6, (1.0, 0))
    m.light(m.top, (1.0, 0))


def light_vessel(m: Any, s: Any, lamps: int = 1) -> None:
    """A floating light: a bluff vessel of three masts with no sails to speak of, moored head to
    her cable, her lanterns at her mastheads and her flag by day."""
    m.turn = 0.6
    n = 9
    half = [
        (
            12 - 24 * i / (n - 1),
            3.1 * math.sin(math.pi * min(1.0, 0.16 + 0.84 * i / (n - 1)) ** 0.8 * 0.86) + 0.35,
        )
        for i in range(n)
    ]
    plan = half + [(x, -y) for x, y in reversed(half)]
    m.prism("red", plan, 0.0, 2.1, -0.35, "wood")
    m.wall("dark", plan, 2.1, 2.9, 0.18)
    m.bar("wood", (12, 0, 2.6), (17.5, 0, 4.8), 0.3)
    m.box("wood", (3.0, 2.4), 2.1, 3.6, (-5, 0))
    lantern = m.top
    masts = ((7.2, lantern * 0.86), (0.0, lantern), (-7.8, lantern * 0.8))
    if lamps == 3:  # in a triangle: the main's above the others
        masts = ((7.2, lantern * 0.72), (0.0, lantern), (-7.8, lantern * 0.72))
    for i, (x, high) in enumerate(masts):
        m.bar("wood", (x, 0, 2.0), (x, 0, high + 3.0), 0.34)
        for side in (-1, 1):
            m.bar("dark", (x - 0.8, 2.8 * side, 2.8), (x, 0, high + 1.0), 0.07)
            m.bar("dark", (x + 0.3, 2.8 * side, 2.8), (x, 0, high + 1.0), 0.07)
        if lamps == 3 or i == 1:
            m.turned("iron", [(0.9, high - 0.8), (0.9, high - 0.6), (0, high - 0.6)], 8, (x, 0))
            m.turned("glass", [(0.75, high - 0.6), (0.75, high + 0.5)], 8, (x, 0))
            m.turned("iron", [(0.9, high + 0.5), (0, high + 1.1)], 8, (x, 0))
            m.light(high, (x, 0))
        if not s.burning and (lamps == 1 or i == 1):
            m.box("red", (1.9, 0.08), high + 1.6, high + 2.7, (x - 1.1, 0), 0.0)


def vent_light(m: Any, s: Any, c="brick", plan="octagon", tall=46.0) -> None:
    """A tall mole-tower in stages: the brick lantern of Naples."""
    z = m.stand(30.0, tall, 11.0)
    low = z + 0.25 * (m.top - z)
    m.square(m.stone, 15.0, 14.0, z, low)
    m.wall(m.stone, _oblong(14, 14), low, low + 1.1, 0.7, 1.3)
    _trunk(m, plan, c, 4.6, 3.2, low, m.top - 2.2, stages=3)
    m.lantern(m.top, 1.8)
    m.light(m.top)


# ---------------------------------------------------------------------------
# Towers
# ---------------------------------------------------------------------------


def watch_tower(
    m,
    s,
    plan="round",
    c="",
    r=4.0,
    tall=18.0,
    least=8.0,
    teeth=False,
    box=False,
    batter=0.16,
    broken=False,
) -> None:
    """A coast's watch-tower: a stout shaft drawn in as it rises, a string course, a parapet, its
    door high in the wall and a ladder to it, a box for the watch."""
    c = c or m.stone
    z = m.stand(least, tall, 2.2 * r)
    top, h = m.top, m.top - z
    roof = top - (1.2 if not box else 3.6)
    r1 = r * (1 - batter)
    if plan == "round":
        m.turned(
            c,
            [
                (r, z),
                (r1, roof - 0.3),
                (r1 + 0.35, roof - 0.2),
                (r1 + 0.35, roof + 0.1),
                (0, roof + 0.1),
            ],
            18,
        )
        ring = _ring(r1 + 0.1, 12)
    elif plan == "octagon":
        m.turned(
            c,
            [
                (r, z),
                (r1, roof - 0.3),
                (r1 + 0.35, roof - 0.2),
                (r1 + 0.35, roof + 0.1),
                (0, roof + 0.1),
            ],
            8,
            turn=math.pi / 8,
        )
        ring = _ring(r1 + 0.1, 8, 0.5)
    else:
        m.square(c, 2 * r, 2 * r1, z, roof)
        ring = _oblong(2 * r1 + 0.4, 2 * r1 + 0.4)
    if broken:
        # its crown half fallen: one side of the parapet stands
        half = ring[: len(ring) // 2 + 1]
        m.wall(c, half, roof, top, 0.7, closed=False)
        m.crag(c, (1.6 * r, 1.2 * r), z, max(z, m.ground) + 1.6, "low", at=(1.4 * r, 0.5 * r))
    else:
        m.wall(c, ring, roof, min(roof + 1.2, top), 0.6, 1.1 if teeth else 0.0)
    if box:
        m.box(c, (0.8 * r, 0.8 * r), roof, top - 0.7)
        m.gable(_roof(m), (r, r), top - 0.7, top, hip=True)
    door = max(z, m.ground) + 0.38 * h
    m.slit(r * (1 - batter * 0.38), door, math.pi, 1.0, 1.9)
    m.slit(r * (1 - batter * 0.7), z + 0.7 * h, 0.4, 0.6, 1.0)
    if m.fine:
        for y in (-0.4, 0.4):
            m.bar("wood", (-r - 1.8, y, max(z, m.ground)), (-r + 0.2, y, door), 0.12)


def mortella(m: Any, s: Any, c: str = "", r: float = 7.5) -> None:
    """The round gun-tower that gave its name to Martello: low, thick, its gun on the roof."""
    c = c or m.stone
    z = m.stand(9.0, 13.0, 15.0)
    m.turned(
        c,
        [
            (r, z),
            (0.88 * r, m.top - 1.6),
            (0.95 * r, m.top - 1.4),
            (0.95 * r, m.top),
            (0.72 * r, m.top),
            (0.72 * r, m.top - 1.5),
            (0, m.top - 1.5),
        ],
        22,
    )
    m.slit(0.95 * r, z + 0.45 * (m.top - z), math.pi, 1.1, 1.9)
    m.slit(0.93 * r, z + 0.55 * (m.top - z), 0.9, 0.7, 0.8)
    m.bar("iron", (0, 0, m.top - 0.4), (3.4, 0.8, m.top + 0.3), 0.6)


def arches(m: Any, s: Any) -> None:
    """Meloria: a square tower carried over the sea on its four arches."""
    m.crag("rock", (16, 11), 0.0, 1.2, "low", wet=1.2)
    m.surf((18, 12))
    legs = 0.42 * m.top
    for x in (-1, 1):
        for y in (-1, 1):
            m.box("limestone", (2.4, 2.4), 0.3, legs, (3.0 * x, 3.0 * y))
    for k in (0, 1):
        for side in (-1, 1):
            p = (0, 3.0 * side) if k == 0 else (3.0 * side, 0)
            size = (4.0, 2.4) if k == 0 else (2.4, 4.0)
            m.box("limestone", size, legs - 1.0, legs, p)
    m.square("limestone", 8.4, 7.4, legs, m.top - 0.9)
    m.box("limestone", (8.2, 8.2), m.top - 0.9, m.top)
    m.slit(3.9, 0.7 * m.top, 0, 1.0, 1.8)


def pisa(m: Any, s: Any) -> None:
    """The leaning tower: white rings of arches one over another, out of the upright."""
    z = m.stand(50.0, 56.0, 14.0)
    rings, lean = 8, 0.075
    for i in range(rings):
        a, b = z + (m.top - z) * i / rings, z + (m.top - z) * (i + 1) / rings
        r = 7.8 if i < rings - 1 else 5.6
        at = (lean * (a - z), 0.0)
        m.turned("marble", [(r - 0.9, a), (r - 0.9, b - 0.9), (r, b - 0.7), (r, b), (0, b)], 20, at)
        if 0 < i < rings - 1 and m.far < 2 * 4000:
            for p in _ring(r - 0.15, 14):
                m.bar("white", (p[0] + at[0], p[1], a), (p[0] + at[0], p[1], b - 0.7), 0.5)


def belem(m: Any, s: Any) -> None:
    """The tower of Belém: its low bastion out into the river, sentry domes at the corners, the
    tower of four storeys behind with its loggia and battlements."""
    z = -0.5
    m.prism("limestone", [(22, -7), (26, 0), (22, 7), (-8, 9), (-8, -9)], z, 9.0, 0.5)
    m.wall("limestone", [(22, -7), (26, 0), (22, 7), (-4, 9), (-4, -9)], 9.0, 10.2, 0.6, 1.4)
    for p in ((22, -7), (26, 0), (22, 7)):
        _pepper(m, "limestone", p, 8.0, 12.4, 1.1, "white")
    top = m.top
    m.square("limestone", 11, 10.6, z, top - 6, (-8, 0))
    m.box("limestone", (12.2, 12.2), top - 6, top - 5.2, (-8, 0))
    m.wall("limestone", _oblong(11.8, 11.8, (-8, 0)), top - 5.2, top - 4.0, 0.6, 1.4)
    m.square("limestone", 7.4, 7.2, top - 5.5, top - 1.2, (-8, 0))
    m.wall("limestone", _oblong(7.2, 7.2, (-8, 0)), top - 1.2, top - 0.2, 0.5, 1.2)
    for x in (-1, 1):
        for y in (-1, 1):
            _pepper(m, "limestone", (-8 + 5.9 * x, 5.9 * y), top - 7.5, top - 2.2, 0.8, "white")
    m.box("white", (1.6, 7.0), 15.5, 18.2, (-2.2, 0))
    m.slit(5.5, 21.5, 0, 1.2, 2.0, (-8, 0))


def _pepper(m: Any, c: str, at, z0: float, z1: float, r: float, dome: str) -> None:
    """A sentry's turret at a wall's corner, under a small dome."""
    m.turned(c, [(0.2, z0 - 1.2), (r, z0), (r, z1 - r)], 8, at)
    m.turned(dome, [(1.15 * r, z1 - r), (0.8 * r, z1 - 0.4 * r), (0, z1)], 8, at)


def hassan(m: Any, s: Any) -> None:
    """The Tower of Hassan: the minaret never finished, a great square of red stone cut off flat,
    its faces worked in blind arches, the broken columns of the mosque before it."""
    z = m.stand(38.0, 46.0, 20.0)
    m.square("ochre", 16.2, 16.0, z, m.top)
    for side in range(4):
        a = side * math.pi / 2
        for y in (-4.4, 0.0, 4.4):
            for lo, hi in ((0.3, 0.56), (0.64, 0.9)):
                x = 8.15
                p = (x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a))
                if m.far < 8000:
                    h = m.top - z
                    m.box("redrock", (0.3, 2.4), z + lo * h, z + hi * h, p, a)
    if m.fine:
        for i in range(5):
            for j in range(4):
                p = (-18 - 7 * i, -12 + 8 * j)
                g = max(z, m.ground)
                m.turned("limestone", [(0.9, g - 1), (0.9, g + 2.5 + (i * 3 + j * 5) % 4)], 8, p)


def clerigos(m: Any, s: Any) -> None:
    """The Clérigos: a dark belfry of granite, very tall and narrow, in storeys of rounded
    corners under a small onion, its church before it."""
    z = m.stand(60.0, 76.0, 14.0)
    h = m.top - z
    for r, a, b in ((4.3, 0.0, 0.3), (4.0, 0.3, 0.52), (3.6, 0.52, 0.74), (2.7, 0.74, 0.88)):
        m.turned(
            "black",
            [
                (r, z + a * h),
                (r, z + b * h - 1),
                (r + 0.8, z + b * h - 0.6),
                (r + 0.8, z + b * h),
                (0, z + b * h),
            ],
            8,
            turn=math.pi / 8,
        )
        m.slit(r * 0.95, z + (a + 0.55 * (b - a)) * h, 0, 1.4, 3.2)
    m.turned(
        "black", [(1.8, z + 0.88 * h), (2.1, z + 0.92 * h), (1.2, z + 0.97 * h), (0, m.top)], 8
    )
    m.box("limestone", (30, 13), z, z + 0.2 * h, (18, 0))
    m.gable("tile", (31, 14), z + 0.2 * h, z + 0.27 * h, (18, 0), ends="limestone")


def belfry(m: Any, s: Any, c="brick", spire=False, tall=58.0) -> None:
    """A town's great square belfry of the northern shore, buttressed, a watch-room on its top."""
    z = m.stand(26.0, tall, 12.0)
    h = m.top - z
    w = max(7.0, 0.2 * h)
    m.square(c, w, 0.94 * w, z, z + 0.8 * h)
    for x in (-1, 1):
        for y in (-1, 1):
            m.square(c, 0.22 * w, 0.16 * w, z, z + 0.84 * h, (0.5 * w * x, 0.5 * w * y))
            m.turned(
                "slate", [(0.13 * w, z + 0.84 * h), (0, z + 0.9 * h)], 6, (0.5 * w * x, 0.5 * w * y)
            )
    m.turned(
        "slate",
        [(0.3 * w, z + 0.8 * h), (0.28 * w, z + 0.9 * h), (0.34 * w, z + 0.9 * h), (0, m.top)],
        8,
    )
    for k in (0.3, 0.55):
        for a in range(4):
            m.slit(0.49 * w, z + k * h, a * math.pi / 2, 1.4, 5.0)


def round_keep(m, s, c="", r=12.0, tall=24.0, inner=True, tops="") -> None:
    """A great round tower of war with its embrasures, a turret on its platform."""
    c = c or m.stone
    z = m.stand(9.0, tall, 1.7 * r)
    roof = m.top - (0.28 * (m.top - z) if inner else 1.4)
    m.turned(
        c, [(1.06 * r, z), (r, roof - 1.6), (1.04 * r, roof - 1.4), (1.04 * r, roof), (0, roof)], 26
    )
    m.wall(c, _ring(r, 16), roof, roof + 1.2, 1.2, 1.8)
    for i in range(8):
        m.slit(1.02 * r, z + 0.5 * (roof - z), TAU * i / 8, 1.3, 1.2)
    if inner:
        m.turned(c, [(0.3 * r, roof), (0.3 * r, m.top - 0.3), (0, m.top)], 12, (0.25 * r, 0))
    if tops:
        m.turned(tops, [(0.36 * r, m.top - 0.5), (0, m.top + 0.2 * r)], 12, (0.25 * r, 0))


def three_lobed(m: Any, s: Any) -> None:
    """Solidor: three round towers grown together, their tops corbelled out."""
    z = m.stand(18.0, 27.0, 11.0)
    for at in _ring(4.0, 3):
        m.turned(
            "granite",
            [(4.2, z), (4.0, m.top - 5), (4.8, m.top - 4), (4.8, m.top - 2.6), (0, m.top - 2.6)],
            16,
            at,
        )
        m.wall(
            "granite",
            [(at[0] + x, at[1] + y) for x, y in _ring(4.5, 10)],
            m.top - 2.6,
            m.top - 1.4,
            0.5,
            1.2,
        )
        m.turned("slate", [(3.6, m.top - 2.4), (0, m.top)], 14, at)


def lantern_tower(m: Any, s: Any) -> None:
    """The Lantern of La Rochelle: a round tower under a tall spire of stone with eight sides,
    crockets up its edges, a turret at its foot."""
    z = m.stand(38.0, 58.0, 12.0)
    h = m.top - z
    deck = z + 0.46 * h
    m.turned(
        "limestone", [(7.4, z), (7.0, deck - 1), (7.7, deck - 0.6), (7.7, deck), (0, deck)], 22
    )
    m.wall("limestone", _ring(7.4, 14), deck, deck + 1.3, 0.5, 1.2)
    m.turned("limestone", [(5.4, deck), (5.0, deck + 4), (0.35, m.top)], 8)
    m.turned("limestone", [(1.5, deck), (1.5, deck + 8), (0, deck + 12)], 8, (5.6, 0))
    if m.fine:
        for k in range(7):
            f = 0.1 + 0.11 * k
            for p in _ring(5.0 * (1 - f) + 0.3, 8):
                q = deck + 4 + f * (m.top - deck - 4)
                m.box("limestone", (0.5, 0.5), q, q + 0.7, p)


def oratory(m: Any, s: Any) -> None:
    """St Catherine's: the chapel's old light-tower, eight-sided, four fins of buttress from its
    shoulders, a tall hat of stone; alone on the down."""
    z = m.stand(10.0, 12.0, 6.0)
    h = m.top - z
    m.turned(
        "limestone",
        [(2.0, z), (1.9, z + 0.62 * h), (2.2, z + 0.64 * h), (0, m.top)],
        8,
        turn=math.pi / 8,
    )
    for i in range(4):
        a = i * math.pi / 2
        p, q = (3.6 * math.cos(a), 3.6 * math.sin(a)), (1.8 * math.cos(a), 1.8 * math.sin(a))
        m.bar("limestone", (*p, z), (*q, z + 0.5 * h), 0.9)


def abbey_mount(m: Any, s: Any) -> None:
    """Mount St Michael: the rock, its ramparts and its town, the abbey's great walls heaped to
    the church on its summit and the square tower."""
    z, top = min(m.low, 0.0), m.top
    m.crag("granite", (130, 105), z, 0.58 * top, "cone", n=26)
    m.turned("granite", [(150, z), (150, 8), (146, 8), (146, 5), (0, 5)], 22)
    for i in range(14):
        a = 0.3 + i * 0.21
        m.house(
            (9, 7), 4, 12 + i % 3 * 2, (122 * math.cos(a), 122 * math.sin(a)), a, "granite", "slate"
        )
    m.box("granite", (74, 46), 0.25 * top, 0.62 * top)
    m.box("granite", (70, 12), 0.3 * top, 0.7 * top, (0, -26))
    for i in range(6):
        m.box("granite", (2, 3), 0.3 * top, 0.68 * top, (-30 + 12 * i, -33))
    m.box("granite", (54, 12), 0.55 * top, 0.78 * top)
    m.gable("slate", (55, 13), 0.78 * top, 0.86 * top, ends="granite")
    m.square("granite", 11, 10, 0.55 * top, top - 5, (-4, 0))
    m.gable("slate", (11, 11), top - 5, top, (-4, 0), hip=True)


def fallen(m: Any, s: Any) -> None:
    """La Higuera: a round tower lying whole on the sand where it fell."""
    z = max(m.ground, 0.2)
    m.turn = 0.7
    r, n = 2.5, 16
    for i in range(n):
        a, b = TAU * i / n, TAU * (i + 1) / n
        mid = (a + b) / 2
        y, up = r * math.cos(mid), r * math.sin(mid) * 0.95
        m.bar(
            "ochre",
            (-8, y, z + r + up),
            (8, 0.85 * y, z + r + 0.85 * up),
            2 * r * math.sin(math.pi / n) + 0.15,
        )
    m.crag("ochre", (4, 3), z - 0.5, z + 1.2, "low", at=(-10.5, 1))


def redoubt(m: Any, s: Any) -> None:
    """The Torre Grande: a great low round tower, and the magazines on the beach behind it."""
    round_keep(m, s, r=10.0, tall=16.0, inner=False)
    for i in range(3):
        g = max(m.ground, 0.5)
        m.house((18, 8), g - 0.5, g + 4.5, (26, -14 + 14 * i), wall="ochre", roof="tile")


# ---------------------------------------------------------------------------
# Churches
# ---------------------------------------------------------------------------


def _nave(m, z, at, long, wide, eaves, c, roof) -> None:
    x, y = at
    m.box(c, (long, wide), z, eaves, at)
    m.gable(roof, (long + 0.4, wide + 0.8), eaves, eaves + 0.5 * wide, at, ends=c)
    if m.fine:
        n = max(3, int(long / 5))
        for side in (-1, 1):
            for i in range(n):
                p = (x + long * ((i + 0.5) / n - 0.5), y + side * (wide / 2))
                m.box("dark", (1.1, 0.3), eaves - 3.4, eaves - 0.9, p)


def parish(
    m,
    s,
    c="",
    spire=False,
    tower_w=6.0,
    tall=26.0,
    least=14.0,
    teeth=True,
    pinnacles=True,
    white=False,
) -> None:
    """A parish church, its length from west to east: the west tower, square, battled and
    pinnacled, or under a spire; the nave, the chancel, and the yard's few trees left out."""
    c = "white" if white else c or m.stone
    m.turn = math.pi / 2  # x to the east
    z = m.stand(least, tall, 14.0)
    h, w = m.top - z, tower_w
    g = max(z, m.ground - 0.5)
    eaves = g + min(0.36 * h, 8.0)
    shaft = z + (0.52 * h if spire else h - (2.0 if pinnacles else 1.0))
    at = (-12.0, 0.0)
    m.square(c, w, 0.94 * w, z, shaft, at)
    for k in (-1, 1):
        for j in (-1, 1):
            m.square(c, 1.1, 0.7, z, z + 0.7 * (shaft - z), (at[0] + k * w / 2, j * w / 2))
            if pinnacles:
                m.turned(
                    c,
                    [(0.45, shaft), (0.45, shaft + 1), (0, shaft + 2.2)],
                    4,
                    (at[0] + 0.44 * k * w, 0.44 * j * w),
                )
    if spire:
        m.turned(m.stone if c != "white" else c, [(0.5 * w, shaft), (0, m.top)], 8, at, math.pi / 8)
    elif teeth:
        m.wall(c, _oblong(0.94 * w, 0.94 * w, at), shaft, shaft + 0.8, 0.4, 0.9)
    else:
        m.gable(_roof(m), (w, w), shaft, m.top, at, hip=True)
    for a in range(4):
        m.slit(0.48 * w, shaft - 3.4, a * math.pi / 2, 1.3, 2.3, at)
    _nave(m, z, (0.5, 0), 20.0, 8.5, eaves, c, _roof(m))
    _nave(m, z, (14.0, 0), 9.0, 6.5, eaves - 1.0, c, _roof(m))


def breton_steeple(m, s, twin=False, domes=False, tall=62.0, least=18.0) -> None:
    """A steeple of Brittany: the tall square tower of granite, its gallery, its open bell-stage,
    the sharp spire among its four small ones; two of them abreast, or the shipowners' tiers of
    domes and lanterns."""
    m.turn = math.pi / 2
    z = m.stand(least, tall, 16.0)
    h = m.top - z
    w = max(4.5, min(8.0, 0.14 * h + 1.5))
    for y in (-0.95 * w, 0.95 * w) if twin else (0.0,):
        at = (-14.0, y)
        a = z + 0.5 * h
        m.square("granite", w, 0.95 * w, z, a, at)
        m.box("granite", (1.15 * w, 1.15 * w), a, a + 0.6, at)
        if domes:
            r, q = 0.46 * w, a + 0.6
            t = (m.top - a) / 3
            for _ in range(3):
                m.turned(
                    "granite",
                    [
                        (r, q),
                        (r, q + 0.5 * t),
                        (1.25 * r, q + 0.55 * t),
                        (0.95 * r, q + 0.75 * t),
                        (0.5 * r, q + t),
                        (0, q + t),
                    ],
                    8,
                    at,
                )
                for i in range(4):
                    m.slit(0.95 * r, q + 0.12 * t, i * math.pi / 2, 0.7 * r, 0.33 * t, at)
                r, q = 0.62 * r, q + t
        else:
            m.turned(
                "granite", [(0.5 * w, a), (0.48 * w, a + 0.12 * h), (0, m.top)], 8, at, math.pi / 8
            )
            for x2 in (-1, 1):
                for y2 in (-1, 1):
                    p = (at[0] + 0.45 * w * x2, at[1] + 0.45 * w * y2)
                    m.turned(
                        "granite", [(0.1 * w, a), (0.1 * w, a + 0.1 * h), (0, a + 0.22 * h)], 6, p
                    )
        for i in range(4):
            m.slit(0.49 * w, z + 0.34 * h, i * math.pi / 2, 0.2 * w, 0.12 * h, at)
    eaves = max(z, m.ground) + min(0.2 * h, 12.0)
    _nave(m, z, (4, 0), 32.0, 11.0, eaves, "granite", "slate")


def chapel(m, s, c="white", tower=False, dome=False, tall=13.0, least=6.0) -> None:
    """A chapel or a hermitage: white walls, a low roof, its bell in a cot over the door; with a
    square tower, or a little dome, where its entry has one."""
    m.turn = math.pi / 2
    z = m.stand(least, tall, 11.0)
    h, g = m.top - z, max(z, m.ground - 0.5)
    eaves = min(g + 4.5, m.top - 2.4)
    _nave(m, z, (0, 0), 13.0, 7.0, eaves, c, _roof(m))
    if tower:
        m.square(c, 4.2, 4.0, z, m.top - 1.0, (-8, 0))
        m.gable(_roof(m), (4.8, 4.8), m.top - 1.0, m.top, (-8, 0), hip=True)
        m.slit(2.1, m.top - 3.4, math.pi, 1.2, 1.8, (-8, 0))
    elif dome:
        m.turned(
            "tile",
            [(3.2, eaves + 1), (3.0, eaves + 2.4), (1.6, m.top - 0.6), (0, m.top)],
            12,
            (3, 0),
        )
    else:
        for y in (-0.75, 0.75):
            m.box(c, (0.7, 0.5), eaves + 2, m.top - 0.7, (-6.3, y))
        m.gable(c, (0.8, 2.3), m.top - 0.7, m.top, (-6.3, 0), ends=c)
    m.slit(6.6, g, math.pi, 1.5, 2.6, c="wood")
    if h > 9:
        m.house((9, 6), z, g + 3.2, (4, 9), wall=c, roof=_roof(m))


def _convent(m, z, long, wide, high, c="white") -> None:
    """The long ranges round a court, and the church on one side of it."""
    g = max(z, m.ground - 0.5)
    for at, size, turn in (
        ((0, -wide / 2), (long, 7), 0.0),
        ((long / 2, 0), (wide, 7), math.pi / 2),
        ((-long / 2, 0), (wide, 7), math.pi / 2),
    ):
        m.box(c, size, z, g + high, at, turn)
        m.gable("tile", (size[0] + 0.4, 7.8), g + high, g + high + 2.2, at, turn, ends=c)
    _nave(m, z, (0, wide / 2), 0.8 * long, 9.0, g + 1.35 * high, c, "tile")
    if m.fine:
        n = int(long / 5)
        for i in range(n):
            for k in range(max(1, int(high / 3.4))):
                p = (long * ((i + 0.5) / n - 0.5), -wide / 2 - 3.5)
                m.box("dark", (0.9, 0.3), g + 1.4 + 3.2 * k, g + 2.8 + 3.2 * k, p)


def convent(m, s, c="white", long=46.0, towers=1, dome=False, tall=26.0) -> None:
    """A convent on its height: the ranges round their court, the church, its belfries."""
    z = m.stand(11.0, tall, 0.5 * long)
    _convent(m, z, long, 0.7 * long, 0.42 * (m.top - z), c)
    y = 0.35 * long
    for x in (-0.4 * long, 0.4 * long)[:towers]:
        m.square(c, 4.6, 4.4, z, m.top - 2.0, (x, y))
        m.turned("tile", [(3.0, m.top - 2.0), (2.0, m.top - 0.7), (0, m.top)], 8, (x, y))
        m.slit(2.3, m.top - 4.6, math.pi, 1.3, 2.2, (x, y))
    if dome:
        q = z + 0.66 * (m.top - z)
        m.turned(
            "lead", [(4.4, q - 3), (4.4, q), (4.0, q + 2), (2.4, q + 4), (0, q + 5)], 14, (0, y)
        )


def mafra(m: Any, s: Any) -> None:
    """Mafra: a palace front of two hundred metres and more, a square pavilion at each end, and in
    its middle the basilica with its two bell-towers and its dome."""
    z = m.stand(58.0, 68.0, 90.0)
    g = max(z, m.ground)
    for y in (-58, 58):
        m.box("limestone", (26, 84), z, g + 21, (0, y))
        m.gable("tile", (85, 27), g + 21, g + 25, (0, y), math.pi / 2, ends="limestone")
    for y in (-106, 106):
        m.box("limestone", (32, 30), z, g + 27, (0, y))
        m.turned("lead", [(21, g + 27), (15, g + 34), (0, g + 39)], 4, (0, y), math.pi / 4)
    m.box("limestone", (60, 32), z, g + 27, (24, 0))
    m.gable("lead", (61, 33), g + 27, g + 34, (24, 0), ends="limestone")
    for y in (-14, 14):
        m.square("limestone", 9, 8.4, z, g + 44, (-10, y))
        m.turned(
            "limestone",
            [(4.2, g + 44), (4.0, g + 55), (4.8, g + 56), (2.5, g + 61), (1.2, g + 64), (0, m.top)],
            8,
            (-10, y),
        )
    m.turned(
        "limestone",
        [
            (9, g + 30),
            (9, g + 46),
            (9.8, g + 47),
            (9, g + 51),
            (6, g + 56),
            (2, g + 59),
            (2, g + 62),
            (0, g + 65),
        ],
        18,
        (30, 0),
    )
    if m.fine:
        for k in range(4):
            for i in range(20):
                for side in (-1, 1):
                    m.box(
                        "dark",
                        (0.3, 1.5),
                        g + 3 + 4.7 * k,
                        g + 5.4 + 4.7 * k,
                        (-13.1, side * (20 + 4 * i)),
                    )


def great_church(
    m, s, c="", towers="one", spire=False, tall=70.0, long=70.0, buttressed=False, least=28.0
) -> None:
    """A cathedral: the high nave and its aisles, and its tower; or Palma's, a cliff of buttresses
    and pinnacles over the sea wall."""
    c, m.turn = c or m.stone, math.pi / 2
    z = m.stand(least, tall, 0.4 * long)
    h = m.top - z
    eaves = z + (0.72 * h if buttressed else 0.38 * h)
    _nave(m, z, (0, 0), long, 0.24 * long, eaves, c, "lead" if not buttressed else c)
    for side in (-1, 1):
        y = side * 0.2 * long
        m.box(c, (0.92 * long, 0.16 * long), z, z + (0.5 if buttressed else 0.22) * h, (0, y))
        n = 14 if buttressed else 7
        for i in range(n if m.far < 9000 else 0):
            x = 0.9 * long * ((i + 0.5) / n - 0.5)
            up = 0.66 if buttressed else 0.3
            m.box(c, (1.5, 3.0), z, z + up * h, (x, y * 1.45))
            m.turned(c, [(0.9, z + up * h), (0, z + (up + 0.09) * h)], 4, (x, y * 1.45))
    if buttressed:
        for x, y in ((-0.5, -0.12), (-0.5, 0.12), (0.5, -0.12), (0.5, 0.12)):
            p = (x * long, y * long)
            m.square(c, 4.5, 3.6, z, z + 0.86 * h, p)
            m.turned(c, [(1.8, z + 0.86 * h), (0, m.top)], 8, p)
        m.square(c, 11, 10, z, z + 0.84 * h, (-0.32 * long, 0.34 * long))
        return
    at = {
        "one": (-0.5 * long, 0.0),
        "aside": (-0.5 * long, 0.22 * long),
        "middle": (0.06 * long, 0.0),
    }[towers]
    w = max(8.0, 0.14 * long)
    body = z + (0.52 * h if spire else h - 3.0)
    if towers == "aside":  # Valencia's: eight-sided, alone at the corner, a bell-cot on its top
        m.turned(
            c, [(0.62 * w, z), (0.6 * w, body), (0.66 * w, body), (0, body)], 8, at, math.pi / 8
        )
        m.box(c, (1.2, 4.0), body, m.top - 0.8, at)
        m.gable(c, (1.2, 4.4), m.top - 0.8, m.top, at, ends=c)
    else:
        m.square(c, w, 0.95 * w, z, body, at)
        m.wall(c, _oblong(w, w, at), body, body + 1.2, 0.5, 1.4)
        if spire:
            m.turned(c, [(0.46 * w, body), (0, m.top)], 8, at, math.pi / 8)
    for a in range(4):
        m.slit(0.49 * w, body - 7, a * math.pi / 2, 1.6, 4.5, at)


def great_dome(m: Any, s: Any) -> None:
    """St Peter's: the drum with its columns, the ribbed dome, the lantern and the cross, over the
    long roof and the two small domes."""
    z = m.stand(110.0, 137.0, 90.0)
    h = m.top - z
    m.box("limestone", (110, 62), z, z + 0.34 * h, (-45, 0))
    m.box("limestone", (60, 120), z, z + 0.34 * h)
    m.turned(
        "limestone",
        [
            (29, z + 0.34 * h),
            (29, z + 0.42 * h),
            (25, z + 0.43 * h),
            (25, z + 0.56 * h),
            (27, z + 0.57 * h),
        ],
        28,
    )
    dome = [
        (24.5 * math.cos(a), z + 0.57 * h + 0.25 * h * math.sin(a))
        for a in (0.0, 0.3, 0.6, 0.9, 1.2, 1.4)
    ]
    m.turned("lead", dome, 28)
    m.turned(
        "limestone",
        [
            (5, z + 0.81 * h),
            (4.4, z + 0.9 * h),
            (5, z + 0.905 * h),
            (1.2, z + 0.96 * h),
            (0, m.top - 2),
        ],
        12,
    )
    m.bar("gilt", (0, 0, m.top - 5), (0, 0, m.top), 0.6)
    for p in _ring(26.5, 16):
        m.bar("limestone", (*p, z + 0.43 * h), (*p, z + 0.56 * h), 2.2)
    for y in (-38, 38):
        m.turned(
            "lead",
            [(8, z + 0.34 * h), (8, z + 0.42 * h), (5, z + 0.48 * h), (0, z + 0.52 * h)],
            16,
            (-30, y),
        )


def temples(m: Any, s: Any) -> None:
    """Paestum: three temples on the plain, each its platform, its ranks of thick columns and what
    is left of its gables."""
    g = m.stand(13.0, 20.0, 60.0)
    for y, long, wide, high, cols in (
        (0, 60, 25, 1.0, 14),
        (-52, 54, 24, 0.72, 18),
        (190, 33, 15, 0.8, 13),
    ):
        h = high * (m.top - g)
        for i, out in enumerate((2.4, 1.6, 0.8)):
            m.box("ochre", (long + out, wide + out), g - 1 + 0.5 * i, g + 0.5 * (i + 1), (0, y))
        for i in range(cols if m.far < 8000 else 0):
            x = long * (i / (cols - 1) - 0.5)
            for side in (-1, 1):
                m.turned(
                    "ochre",
                    [(1.05, g + 1.5), (0.75, g + 0.62 * h), (1.25, g + 0.68 * h)],
                    8,
                    (x, y + side * wide / 2),
                )
        for i in range(1, 5 if m.far < 8000 else 1):
            for e in (-1, 1):
                m.turned(
                    "ochre",
                    [(1.05, g + 1.5), (0.75, g + 0.62 * h), (1.25, g + 0.68 * h)],
                    8,
                    (e * long / 2, y + wide * (i / 5 - 0.5)),
                )
        m.wall("ochre", _oblong(long, wide, (0, y)), g + 0.68 * h, g + 0.84 * h, 2.2)
        if high > 0.75:
            for e in (-1, 1):
                m.gable(
                    "ochre", (2.0, wide + 1.5), g + 0.84 * h, g + h, (e * long / 2, y), ends="ochre"
                )


# ---------------------------------------------------------------------------
# Castles and forts
# ---------------------------------------------------------------------------


def bastions(r: float, n: int, deep: float = 0.62) -> list[tuple[float, float]]:
    """A fort's trace: `n` bastions, each its point and its two shoulders, and the curtains."""
    pts = []
    for i in range(n):
        a = TAU * (i + 0.5) / n
        gap = math.pi / n
        for off, k in (
            (-0.42 * gap, deep),
            (-0.34 * gap, 0.8),
            (0.0, 1.0),
            (0.34 * gap, 0.8),
            (0.42 * gap, deep),
        ):
            pts.append((r * k * math.cos(a + off), r * k * math.sin(a + off)))
    return pts


def _barracks(m: Any, z: float, size: float, c: str) -> None:
    roof = _roof(m)
    m.house((0.5 * size, 0.16 * size), z - 1, z + 4.5, (0, -0.18 * size), wall=c, roof=roof)
    m.house((0.4 * size, 0.14 * size), z - 1, z + 4.0, (0.05 * size, 0.2 * size), wall=c, roof=roof)
    m.house(
        (0.3 * size, 0.13 * size), z - 1, z + 5.0, (-0.24 * size, 0.02 * size), math.pi / 2, c, roof
    )


def bastioned(m, s, c="", n=4, r=60.0, wall=8.0, keep="", tall=32.0, turn=0.3, rock=False) -> None:
    """A citadel in the engineers' way: low thick walls in a star of bastions, their sentry boxes at
    the points, the barracks' roofs over them, and the flag."""
    c, m.turn = c or m.stone, turn
    z = m.stand(10.0, tall, 0.8 * r)
    if rock:
        _sea_rock(m, r)
    deck = min(max(z, m.ground) + wall, m.top - 2.5)
    pts = bastions(r, n)
    m.prism(c, pts, z - 1, deck, 2.0, "grass")
    m.wall(c, pts, deck, deck + 1.5, 1.6, 2.4)
    for i in range(n):
        a = TAU * (i + 0.5) / n
        _pepper(m, c, (r * math.cos(a), r * math.sin(a)), deck, deck + 3.6, 1.0, c)
    _barracks(m, deck, 0.95 * r, c)
    if keep == "round":
        m.turned(c, [(0.16 * r, deck - 1), (0.15 * r, m.top - 1.3), (0, m.top - 1.3)], 18)
        m.wall(c, _ring(0.15 * r, 12), m.top - 1.3, m.top, 0.8, 1.4)
    elif keep == "square":
        m.square(c, 0.3 * r, 0.28 * r, deck - 1, m.top - 1.2)
        m.wall(c, _oblong(0.28 * r, 0.28 * r), m.top - 1.2, m.top, 0.8, 1.4)
    _staff(m, max(m.top, deck + 5), (-0.3 * r, 0))


def _staff(m: Any, z: float, at) -> None:
    if m.fine:
        m.bar("white", (*at, z - 9), (*at, z + 5), 0.25)


def _sea_rock(m: Any, r: float) -> None:
    """The rock a fort stands on in the sea, where the land is not drawn."""
    if m.ground <= 3.0:
        m.crag(
            "rock",
            (1.18 * r, 1.05 * r),
            0.0,
            max(2.5, min(0.35 * m.top, 6.0)),
            "table",
            wet=1.2,
            n=26,
        )
        m.surf((1.2 * r, 1.07 * r))


def kings_fort(m, s, r=14.0, lobes=6, c="", tall=18.0) -> None:
    """One of King Henry's: a round keep with its cap, ringed by low round bastions, all of them
    curved against shot."""
    c = c or m.stone
    z = m.stand(9.0, tall, 2.2 * r)
    g = max(z, m.ground)
    h = m.top - g
    low, mid = g + 0.42 * h, g + 0.66 * h
    if lobes:
        for p in _ring(1.15 * r, lobes):
            m.turned(
                c,
                [
                    (0.62 * r, z - 1),
                    (0.58 * r, low - 0.8),
                    (0.5 * r, low),
                    (0.42 * r, low),
                    (0.42 * r, low - 1),
                    (0, low - 1),
                ],
                16,
                p,
            )
            for i in range(3):
                a = math.atan2(p[1], p[0]) + (i - 1) * 0.7
                m.slit(0.6 * r, g + 0.16 * h, a, 1.2, 0.9, p)
    m.turned(c, [(0.95 * r, z - 1), (0.9 * r, mid - 0.9), (0.82 * r, mid), (0, mid)], 22)
    m.turned(
        c,
        [(0.5 * r, mid - 1), (0.48 * r, m.top - 2.4), (0.42 * r, m.top - 1.6), (0, m.top - 1.6)],
        18,
    )
    m.turned("lead", [(0.16 * r, m.top - 1.6), (0.16 * r, m.top - 0.7), (0, m.top)], 8)
    _staff(m, m.top, (0.3 * r, 0))


def pendennis(m: Any, s: Any) -> None:
    """Pendennis: the round keep and its square gatehouse, within the long bastioned wall of the
    Queen's time on the headland's top."""
    m.turn = -0.35
    z = m.stand(13.0, 19.0, 40.0)
    g = max(z, m.ground)
    pts = [(1.5 * x, 0.85 * y) for x, y in bastions(88, 5)]
    m.prism("granite", pts, g - 9, g + 2.5, 2.0, "grass")
    m.wall("granite", pts, g + 2.5, g + 3.8, 1.4, 2.4)
    m.turned(
        "granite",
        [(8.6, g), (8.4, m.top - 5), (8.9, m.top - 4.6), (8.9, m.top - 4), (0, m.top - 4)],
        22,
    )
    m.wall("granite", _ring(8.6, 12), m.top - 4, m.top - 2.9, 0.7, 1.5)
    m.turned("granite", [(3.2, m.top - 4), (3.0, m.top - 0.5), (0, m.top)], 12, (1, 0))
    m.turned("granite", [(15, g), (14.6, g + 5.4), (13.6, g + 5.6), (13.6, g + 4.6)], 16)
    m.box("granite", (9, 10), g, m.top - 6, (-11, 0))
    m.wall("granite", _oblong(9, 10, (-11, 0)), m.top - 6, m.top - 5, 0.6, 1.3)
    for i in range(3):
        m.house((26, 8), g, g + 8.5, (-50 + 34 * i, 26), wall="granite", roof="slate")
    _staff(m, m.top, (1, 0))


def st_mawes(m: Any, s: Any) -> None:
    """St Mawes: the round keep in its clover of three lower bastions, and the stair turret."""
    z = m.stand(12.0, 17.0, 24.0)
    g = max(z, m.ground)
    for p in _ring(10.5, 3):
        m.turned(
            "granite",
            [(8.6, z - 1), (8.4, g + 6.0), (8.9, g + 6.4), (8.9, g + 7.2), (0, g + 7.2)],
            18,
            p,
        )
        m.wall(
            "granite", [(p[0] + x, p[1] + y) for x, y in _ring(8.6, 10)], g + 7.2, g + 8.3, 0.8, 1.5
        )
    m.turned("granite", [(7.6, z - 1), (7.4, m.top - 3.2), (0, m.top - 3.2)], 20)
    m.wall("granite", _ring(7.3, 12), m.top - 3.2, m.top - 2.0, 0.7, 1.4)
    m.turned("granite", [(1.9, m.top - 4), (1.8, m.top - 1.4)], 10, (-3, 2))
    m.turned("lead", [(2.0, m.top - 1.4), (1.4, m.top - 0.5), (0, m.top)], 10, (-3, 2))
    _staff(m, m.top, (2, 0))


def square_castle(
    m,
    s,
    c="",
    size=34.0,
    round_towers=False,
    keep=True,
    tall=30.0,
    least=9.0,
    rock=False,
    turn=0.35,
    teeth=True,
) -> None:
    """A castle of the old way: four walls, a tower at each corner, battled, and the keep."""
    c, m.turn = c or m.stone, turn
    z = m.stand(least, tall, 0.8 * size)
    if rock:
        _sea_rock(m, 0.75 * size)
    g = max(z, m.ground)
    h = m.top - g
    wall, corner = g + 0.5 * h, g + (0.7 if keep else 1.0) * h - (0 if keep else 1.0)
    pts, w = _oblong(size, 0.82 * size), max(3.4, 0.11 * size)
    m.prism(c, pts, z - 1, wall - 1.2, 0.8, "limestone")
    m.wall(c, pts, wall - 1.2, wall, 1.2, 1.5 if teeth else 0.0)
    for p in pts:
        if round_towers:
            m.turned(
                c, [(1.15 * w, z - 1), (w, corner - 0.6), (1.12 * w, corner), (0, corner)], 14, p
            )
            m.wall(
                c,
                [(p[0] + x, p[1] + y) for x, y in _ring(1.05 * w, 9)],
                corner,
                corner + 1,
                0.5,
                1.2,
            )
        else:
            m.square(c, 2.1 * w, 1.9 * w, z - 1, corner, p)
            m.wall(c, _oblong(1.9 * w, 1.9 * w, p), corner, corner + 1, 0.5, 1.2)
    if keep:
        k = 0.34 * size
        at = (-0.14 * size, 0.06 * size)
        m.square(c, k, 0.95 * k, wall - 3, m.top - 1.2, at)
        m.wall(c, _oblong(0.95 * k, 0.95 * k, at), m.top - 1.2, m.top, 0.6, 1.3)
        for a in range(4):
            m.slit(0.49 * k, wall + 0.25 * h, a * math.pi / 2, 0.9, 1.8, at)
    else:
        m.house((0.5 * size, 0.2 * size), wall - 3, wall + 1.5, (0, 0), wall=c, roof=_roof(m))
    _staff(m, m.top, (0.2 * size, 0))


def crag_castle(
    m, s, c="", size=70.0, tall=42.0, towers=5, church=False, round_towers=True
) -> None:
    """A castle grown over its rock: walls that follow the ground in two rings, towers at their
    turnings, the old work highest."""
    c, m.turn = c or m.stone, 0.25 + 0.1 * (m.seed % 7)
    z = m.stand(16.0, tall, 0.55 * size)
    if m.ground <= 3.0:
        _sea_rock(m, 0.6 * size)
    g = max(z, m.ground)
    h = m.top - g
    for k, (r, up) in enumerate(((0.5 * size, 0.34), (0.3 * size, 0.6))):
        n = towers + 2 - k
        pts = [
            (
                1.25 * r * (1 + 0.13 * math.sin(2.4 * i + m.seed + k)) * math.cos(TAU * i / n),
                r * math.sin(TAU * i / n),
            )
            for i in range(n)
        ]
        m.prism(c, pts, z - 2, g + up * h, 1.4, "limestone")
        m.wall(c, pts, g + up * h, g + up * h + 1.3, 0.9, 1.6)
        for i, p in enumerate(pts):
            if (i + k) % 2:
                continue
            high = g + (up + 0.12 + 0.03 * (i % 3)) * h
            if round_towers:
                m.turned(
                    c,
                    [
                        (4.0, z - 2),
                        (3.5, high),
                        (3.9, high + 0.4),
                        (3.9, high + 1.4),
                        (0, high + 1.4),
                    ],
                    14,
                    p,
                )
            else:
                m.square(c, 7, 6.4, z - 2, high, p)
                m.wall(c, _oblong(6.4, 6.4, p), high, high + 1, 0.5, 1.2)
    w = 0.17 * size
    m.square(c, w, 0.94 * w, g + 0.4 * h, m.top - 1.2, (-0.08 * size, 0))
    m.wall(c, _oblong(0.94 * w, 0.94 * w, (-0.08 * size, 0)), m.top - 1.2, m.top, 0.6, 1.4)
    m.house(
        (0.26 * size, 0.1 * size),
        g + 0.4 * h,
        g + 0.72 * h,
        (0.13 * size, 0.04 * size),
        wall=c,
        roof=_roof(m),
    )
    if church:
        _nave(m, g, (0.1 * size, 0.18 * size), 22, 9, g + 0.66 * h, c, _roof(m))
    _staff(m, m.top, (-0.08 * size, 0))


def island_mount(m: Any, s: Any) -> None:
    """St Michael's Mount: the steep isle, trees and crags up its sides, the castle and its church
    tower crowning it, the few houses of the harbour at its foot."""
    z, top = min(m.low, 0.0), m.top
    crown = max(top - 17.0, 0.0)
    if m.ground < 10.0:  # the isle is not drawn: its rock
        m.crag("granite", (150, 115), z, crown + 2, "cone", n=26)
    g = max(m.ground, crown) - 2
    foot = min(m.low, g - 6)
    m.box("granite", (38, 17), foot, g + 11)
    m.wall("granite", _oblong(38, 17), g + 11, g + 12, 0.6, 1.4)
    m.box("granite", (16, 22), foot, g + 9, (-17, 3))
    m.gable("slate", (17, 23), g + 9, g + 12, (-17, 3), ends="granite")
    m.square("granite", 6.5, 6.2, g, top - 1.2, (3, 0))
    m.wall("granite", _oblong(6.2, 6.2, (3, 0)), top - 1.2, top - 0.2, 0.5, 1.2)
    m.turned("granite", [(1.1, top - 3), (1.0, top + 1.0), (0, top + 1.8)], 8, (6, 3))
    for i in range(5):
        m.slit(8.6, g + 5, math.pi / 2, 1.2, 2.2, (-14 + 7 * i, 0))
        m.house((9, 6), 2, 7.5, (150, -24 + 12 * i), wall="granite", roof="slate")


def star_castle(m: Any, s: Any) -> None:
    """Star Castle: a house of two storeys within a wall of eight points."""
    z = m.stand(9.0, 13.0, 20.0)
    g = max(z, m.ground)
    star = [
        (r * math.cos(TAU * i / 16), r * math.sin(TAU * i / 16))
        for i in range(16)
        for r in [17.0 if i % 2 else 11.5]
    ]
    m.prism("granite", star, z - 1, g + 4.5, 0.5, "grass")
    m.wall("granite", star, g + 4.5, g + 5.6, 0.7, 1.3)
    m.box("granite", (14, 14), g + 3, m.top - 3.4, turn=math.pi / 4)
    m.gable("slate", (15, 15), m.top - 3.4, m.top, turn=math.pi / 4, hip=True)
    for p in _ring(5.5, 4):
        m.box("granite", (1.2, 1.2), m.top - 3, m.top + 0.6, p)


def sea_fort(m, s, form="round", r=17.0, c="", tower=0.0, tall=20.0, tops=False) -> None:
    """A fort that fills its rock: its walls rising from the water, guns in one tier or two."""
    c = c or m.stone
    z = m.stand(8.0, tall, r)
    _sea_rock(m, 1.05 * r)
    g = max(z, m.ground, 1.0)
    deck = m.top - (tower or 2.0)
    pts = {
        "round": _ring(r, 24),
        "square": _oblong(1.8 * r, 1.5 * r),
        "oval": [(1.5 * x, y) for x, y in _ring(r, 22)],
        "star": bastions(1.3 * r, 4),
        "horn": [
            (1.7 * r, 0),
            (0.5 * r, 0.9 * r),
            (-1.2 * r, 0.8 * r),
            (-1.2 * r, -0.8 * r),
            (0.5 * r, -0.9 * r),
        ],
    }[form]
    m.prism(c, pts, min(z, g - 1), deck, 1.4, "limestone")
    m.wall(c, pts, deck, deck + 1.4, 1.2, 1.9)
    n = len(pts)
    for i in range(0, n, 2 if n > 12 else 1):
        a, b = pts[i], pts[(i + 1) % n]
        mid = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        out = math.hypot(*mid)
        m.slit(out + 0.5, g + 0.45 * (deck - g), math.atan2(mid[1], mid[0]), 1.4, 1.2)
    _barracks(m, deck, 0.9 * r, c)
    if tower:
        m.turned(
            c,
            [
                (0.32 * r, deck - 1),
                (0.3 * r, m.top - 1.2),
                (0.36 * r, m.top - 1),
                (0.36 * r, m.top),
                (0, m.top),
            ],
            16,
            (-0.4 * r, 0),
        )
    _staff(m, m.top, (0.3 * r, 0))


def chateau_dif(m: Any, s: Any) -> None:
    """If: the white rock walled to its edges, the square castle on it, its three round towers."""
    if m.ground <= 6.0:
        m.crag("limestone", (88, 62), 0.0, 9.0, "table", wet=0.6, n=26)
        m.surf((90, 64))
    g = max(m.ground, 8.0)
    m.wall(
        "limestone", [(1.3 * x, 0.9 * y) for x, y in bastions(58, 6, 0.8)], g - 5, g + 3, 1.4, 2.0
    )
    m.top = max(m.top, g + 16)
    m.box("limestone", (28, 28), g - 2, m.top - 7)
    m.wall("limestone", _oblong(28, 28), m.top - 7, m.top - 5.8, 1.0, 1.6)
    for p, r, top in (
        ((-14, -14), 7.5, m.top),
        ((-14, 14), 5.6, m.top - 4),
        ((14, 14), 5.6, m.top - 4),
    ):
        m.turned("limestone", [(1.06 * r, g - 2), (r, top - 1.4), (1.05 * r, top), (0, top)], 18, p)
        m.wall(
            "limestone", [(p[0] + x, p[1] + y) for x, y in _ring(r, 10)], top, top + 1.1, 0.7, 1.5
        )


def ruin(m, s, c="", size=42.0, tall=16.0) -> None:
    """A castle thrown down: lengths of its wall, each broken at another height, and a stump of
    tower among the stones."""
    c, m.turn = c or m.stone, 0.4
    z = m.stand(7.0, tall, 0.8 * size)
    g = max(z, m.ground)
    h = m.top - g
    pts = _ring(0.55 * size, 9)
    for i, share in enumerate((0.45, 0.2, 0.62, 0.0, 0.34, 0.5, 0.0, 0.28, 0.55)):
        if share:
            m.wall(c, [pts[i], pts[(i + 1) % 9]], z - 1, g + share * h, 1.6, closed=False)
    m.turned(c, [(4.4, z - 1), (4.0, g + 0.72 * h)], 14, pts[2])
    m.wall(
        c,
        [(pts[2][0] + x, pts[2][1] + y) for x, y in _ring(3.9, 12)[:6]],
        g + 0.7 * h,
        m.top,
        0.8,
        closed=False,
    )
    for i in range(4):
        at = (0.2 * size * math.cos(1.9 * i), 0.26 * size * math.sin(1.9 * i + 1))
        m.crag(c, (4.5, 3.2), g - 1, g + 1.2 + 0.5 * (i % 2), "low", at=at, seed=i, n=10)


def portchester(m: Any, s: Any) -> None:
    """Portchester: the Romans' great square of flint wall with its round bastions, the Normans'
    tall keep in its corner."""
    z = m.stand(15.0, 32.0, 90.0)
    g = max(z, m.ground)
    pts = _oblong(185, 185)
    m.wall("limestone", pts, z - 1, g + 6, 2.6, 2.0)
    for side in range(4):
        a, b = pts[side], pts[(side + 1) % 4]
        for i in range(5):
            p = (a[0] + (b[0] - a[0]) * i / 5, a[1] + (b[1] - a[1]) * i / 5)
            m.turned("limestone", [(3.2, z - 1), (3.2, g + 7), (0, g + 7)], 12, p)
    at = (-82, -82)
    m.square("limestone", 17, 16.4, z - 1, m.top - 1.2, at)
    m.wall("limestone", _oblong(16.4, 16.4, at), m.top - 1.2, m.top, 0.7, 1.6)
    _nave(m, z, (60, 55), 26, 8, g + 6, "limestone", "slate")


def dover(m: Any, s: Any) -> None:
    """Dover: the great square keep in its ring of square towers, the long outer wall along the
    cliff, and the old church and the Romans' lighthouse by it."""
    m.turn = 0.5
    z = m.stand(26.0, 36.0, 60.0)
    g = max(z, m.ground)
    outer = [(150, -20), (110, 95), (0, 130), (-120, 90), (-165, -20), (-90, -95), (70, -90)]
    m.wall("granite", outer, g - 12, g + 7, 2.2, 2.0)
    for i, p in enumerate(outer):
        m.turned("granite", [(5.2, g - 12), (4.8, g + 11), (0, g + 11)], 14, p)
        q = outer[(i + 1) % len(outer)]
        m.square("granite", 8, 7.6, g - 12, g + 10, ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2))
    inner = _ring(44, 10)
    m.wall("granite", inner, z - 1, g + 10, 2.0, 1.8)
    for p in inner:
        m.square("granite", 8.5, 8.2, z - 1, g + 13, p)
    m.square("limestone", 30, 29, z - 1, m.top - 2)
    for x in (-1, 1):
        for y in (-1, 1):
            m.square("limestone", 6.5, 6.2, z - 1, m.top, (13.4 * x, 13.4 * y))
    m.wall("limestone", _oblong(29, 29), m.top - 2, m.top - 0.8, 0.9, 1.6)
    m.turned("brick", [(5.5, g), (4.3, g + 12.5), (0, g + 12.5)], 8, (100, 20))
    _nave(m, g - 2, (84, 20), 22, 9, g + 8, "granite", "tile")


def round_hilltop(m: Any, s: Any) -> None:
    """Bellver: a perfect round of two storeys, three half towers on it and the tall one apart,
    joined by its bridge."""
    z = m.stand(20.0, 30.0, 32.0)
    g = max(z, m.ground)
    wall = g + 0.5 * (m.top - g)
    m.turned("limestone", [(24, z - 1), (23, wall), (0, wall)], 30)
    m.wall("limestone", _ring(22.5, 24), wall, wall + 1.2, 0.9, 1.6)
    for i in range(3):
        a = math.pi / 2 * (i + 1)
        m.turned(
            "limestone",
            [(7, z - 1), (5.6, wall + 3), (6.2, wall + 4.2), (0, wall + 4.2)],
            16,
            (23 * math.cos(a), 23 * math.sin(a)),
        )
    m.turned(
        "limestone",
        [(8, z - 1), (6, m.top - 2), (6.8, m.top - 1.2), (6.8, m.top), (0, m.top)],
        18,
        (34, 0),
    )
    m.box("limestone", (8, 2.6), wall - 2, wall, (26, 0))


def chapel_fort(m: Any, s: Any) -> None:
    """Notre Dame de la Garde: the King's small three-cornered fort on the bare top, the chapel
    within it and the signal's mast."""
    z = m.stand(12.0, 20.0, 30.0)
    g = max(z, m.ground)
    pts = [(34, 0), (10, 17), (-28, 15), (-28, -15), (10, -17)]
    m.prism("limestone", pts, z - 2, g + 6, 1.5, "limestone")
    m.wall("limestone", pts, g + 6, g + 7.3, 1.0, 1.6)
    _nave(m, g + 5, (-8, 0), 18, 8, g + 10, "white", "tile")
    m.square("white", 4, 3.8, g + 5, m.top - 1, (-18, 0))
    m.gable("tile", (4.4, 4.4), m.top - 1, m.top, (-18, 0), hip=True)
    m.bar("wood", (20, 0, g + 6), (20, 0, m.top + 8), 0.4)
    m.bar("wood", (20, -4, m.top + 5), (20, 4, m.top + 5), 0.25)


# ---------------------------------------------------------------------------
# Beacons, the mill, the sea marks
# ---------------------------------------------------------------------------


def windmill(m: Any, s: Any) -> None:
    """A tower mill: the round stone tower, its boat of a cap, and four sails set to the wind."""
    z = m.stand(9.0, 12.0, 8.0)
    m.top = max(m.top, z + 9.5)
    cap = m.top - 2.2
    m.turned("white", [(3.6, z), (2.7, cap), (0, cap)], 18)
    m.turned("wood", [(3.0, cap), (2.9, cap + 0.5), (1.9, cap + 1.6), (0, m.top)], 12)
    hub, arm = (3.4, 0.0, cap + 0.7), 7.4
    m.bar("wood", (0, 0, cap + 0.6), hub, 0.45)
    for i in range(4):
        a = 0.5 + i * math.pi / 2
        y, up = math.cos(a), math.sin(a)
        tip = (hub[0], arm * y, hub[2] + arm * up)
        m.bar("wood", hub, tip, 0.25)
        if m.far < 6000:
            # the sail's frame on its trailing side, its cloth half rolled
            for k in range(6):
                q = 0.22 + 0.15 * k
                p = (hub[0], arm * q * y, hub[2] + arm * q * up)
                m.bar("wood", p, (p[0], p[1] - 1.5 * up, p[2] + 1.5 * y), 0.1)
            for off in (0.45, 0.95, 1.4):
                p0, p1 = (
                    (hub[0] + 0.08, arm * 0.22 * y - off * up, hub[2] + arm * 0.22 * up + off * y),
                    (hub[0] + 0.08, arm * 0.97 * y - off * up, hub[2] + arm * 0.97 * up + off * y),
                )
                m.bar("canvas" if off < 1.2 else "wood", p0, p1, 0.5 if off < 1.2 else 0.1)
    m.slit(3.5, z + 0.6, math.pi, 1.1, 2.0, c="wood")
    m.slit(3.0, z + 5.2, 0.9, 0.7, 0.9)
    m.house((7, 4.5), z, max(z, m.ground) + 2.6, (-3, 11), wall="granite", roof="slate")


def obelisk(m: Any, s: Any, c: str = "white") -> None:
    """A daymark of masonry, round and drawn to a point, whitewashed: St Martin's."""
    z = m.stand(9.0, 12.0, 6.0)
    m.turned(c, [(2.9, z), (2.8, z + 1.2), (2.4, z + 1.3), (1.9, m.top - 3.4), (0, m.top)], 18)
    m.slit(2.6, z + 0.6, 0.0, 0.9, 1.6)


def pyramid_rock(m: Any, s: Any) -> None:
    """Brehon: a low rock with a pyramid of stone twenty feet high upon it."""
    foot = m.top - 6.1
    m.crag("granite", (15, 11), 0.0, max(foot + 0.5, 1.2), "low", wet=min(1.4, foot))
    m.crag("granite", (6, 4), 0.0, 1.0, "low", at=(17, 9), wet=1.0, seed=3)
    m.surf((17, 12))
    m.square("limestone", 4.6, 0.7, foot - 0.3, m.top)


def timber_tower(m: Any, s: Any) -> None:
    """La Coubre: a high open tower of timber, its legs braced, a boarded head."""
    z = m.stand(14.0, 22.0, 7.0)
    head = m.top - 3.4
    legs = [
        ((3.6 * x, 3.6 * y), (1.5 * x, 1.5 * y)) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))
    ]
    for (x0, y0), (x1, y1) in legs:
        m.bar("wood", (x0, y0, z), (x1, y1, head), 0.45)
    for k in range(4):
        f, g = k / 4, (k + 1) / 4
        for i in range(4):
            (a0, a1), (b0, b1) = legs[i], legs[(i + 1) % 4]
            p = (a0[0] + (a1[0] - a0[0]) * f, a0[1] + (a1[1] - a0[1]) * f, z + (head - z) * f)
            q = (b0[0] + (b1[0] - b0[0]) * g, b0[1] + (b1[1] - b0[1]) * g, z + (head - z) * g)
            r = (a0[0] + (a1[0] - a0[0]) * g, a0[1] + (a1[1] - a0[1]) * g, z + (head - z) * g)
            m.bar("wood", p, q, 0.22)
            m.bar("wood", r, q, 0.22)
    m.box("wood", (4.0, 4.0), head, head + 2.2)
    m.gable("wood", (4.6, 4.6), head + 2.2, m.top, hip=True)


def farm(m: Any, s: Any) -> None:
    """The Golden Farm: a great ochre-washed house over its walled garden."""
    z = m.stand(10.0, 15.0, 24.0)
    g = max(z, m.ground)
    m.box("gilt", (16, 26), z - 1, m.top - 3)
    m.gable("tile", (27, 17), m.top - 3, m.top, turn=math.pi / 2, hip=True)
    m.box("gilt", (9, 9), z - 1, g + 5, (3, 17))
    m.wall("white", _oblong(44, 50, (26, 4)), z - 3, g + 2.4, 0.8)
    for k in range(5):
        for h in (1.5, 5.0):
            m.slit(8.0, g + h, 0.0, 1.2, 1.9, (0, -10 + 5 * k))
    for i in range(6):
        p = (18 + 5.5 * (i % 3) * 1.4, -8 + 13 * (i // 3))
        m.turned("grass", [(0.3, g), (1.9, g + 1.8), (1.4, g + 3.4), (0, g + 4.4)], 8, p)


def white_tower(m: Any, s: Any) -> None:
    """St Helens: the old church's tower alone, its seaward face whitened for a mark."""
    z = m.stand(10.0, 15.0, 8.0)
    m.square("limestone", 6.4, 6.0, z, m.top - 1)
    m.wall("limestone", _oblong(6.0, 6.0), m.top - 1, m.top, 0.5, 1.1)
    m.box("white", (0.3, 6.5), z, m.top + 0.1, (3.2, 0))
    m.box("brick", (2.5, 1.2), z, z + 7, (-3.6, 2.4))
    m.box("brick", (2.5, 1.2), z, z + 7, (-3.6, -2.4))


def pedestal(m: Any, s: Any) -> None:
    """A square leaning rock upon its hill."""
    z = m.stand(9.0, 14.0, 14.0)
    m.crag("granite", (9, 8), z - 1, z + 0.35 * (m.top - z), "low")
    h = m.top - z
    for k in range(4):
        m.box(
            "granite",
            (7 - 0.5 * k, 6.4),
            z + 0.2 * h * (k + 0.9),
            z + 0.2 * h * (k + 1.95),
            (0.9 * k, 0),
            0.06 * k,
        )


# ---------------------------------------------------------------------------
# Dangers
# ---------------------------------------------------------------------------


def head_now(s: Any) -> tuple[float, float]:
    """How high above the water the highest head of a danger stands now, and how high the rest of
    it, its entry's figures and the tide: a head that covers, its `dries_m` less the tide."""
    f = s.feature
    dries = None if f.dries_m is None else float(f.dries_m) - s.tide_m
    high = float(f.height_m or 0.0) if f.kind != "drying" else 0.0
    if dries is None:
        main = high if high > 0.0 else -s.tide_m
        return max(main, 0.15), max(0.45 * main, 0.0)
    if high > max(float(f.dries_m), 0.0):
        return high, max(dries, 0.0)
    return max(dries, 0.15), max(0.8 * dries - 0.1, 0.0)


def rocks(
    m,
    s,
    n=1,
    form="stack",
    c="rock",
    wide=0.0,
    lean=1.0,
    spread=0.0,
    others="",
    ratio=0.55,
    long=1.0,
) -> None:
    """Rocks that stand or cover: the chief of them at the entry's own place and height, `wide`
    metres each way from its middle, and the rest of their number about it, lower, no farther than
    the entry's extent or `HEADS_M`; weed on what the tide covers, and the sea breaking on all."""
    from freesail.api.viewer_marks import HEADS_M

    f = s.feature
    main, rest = head_now(s)
    extent = float(f.extent_m or 0.0)
    w = wide or (min(0.5 * extent, 2.2 * main + 9.0) if extent and n == 1 else 0.9 * main + 4.0)
    covers = max(s.high_m - s.tide_m, 0.0)  # the tide has so much yet to rise here
    wet = min(
        covers + 0.3,
        main * (1.0 if f.covered(s.high_m) or (f.dries_m or 0.0) > (f.height_m or 0.0) else 0.4),
    )
    turn = 0.37 * (m.seed % 17)
    m.crag(c, (w * long, 0.72 * w * lean), 0.0, main, form, turn=turn, wet=wet)
    m.surf((w * long + 0.5, 0.72 * w * lean + 0.5), turn=turn)
    if n < 2:
        return
    reach = min(0.5 * extent if extent else 3.2 * w, HEADS_M)
    reach = spread or max(reach, 1.9 * w)
    for i in range(1, n):
        a = 2.4 * i + 0.7 * m.seed
        r = reach * (0.5 + 0.5 * ((i * 7 + m.seed) % 10) / 10)
        k = ratio * (0.7 + 0.5 * ((i * 5 + m.seed) % 7) / 7)
        high = max(rest if f.dries_m is not None else k * main, 0.0) * (1 - 0.12 * (i % 3))
        at = (r * math.cos(a), r * math.sin(a))
        size = (max(k * w, 2.0), max(0.66 * k * w, 1.5))
        if high > 0.12:
            m.crag(
                c,
                size,
                0.0,
                high,
                others or form,
                at,
                a,
                min(wet, 0.6 * high if high > 2 else high),
                i,
            )
        m.surf((size[0] + 0.4, size[1] + 0.4), at, a, i)


def ledge(m: Any, s: Any, n: int = 7, c: str = "rock", flat: bool = False) -> None:
    """A ledge as the tide leaves it: many low heads, or flat shelves, dark with weed."""
    main, rest = head_now(s)
    extent = float(s.feature.extent_m or 40.0)
    w = min(0.16 * extent + 3.0, 26.0) if flat else min(0.05 * extent + 3.0, 15.0)
    wet = min(main, max(s.high_m - s.tide_m, 0.0) + 0.3)
    reach = min(0.45 * extent, 110.0)
    run = 0.5 * (m.seed % 13)
    for i in range(n):
        along = reach * (i / max(n - 1, 1) - 0.5) * 1.6 if i else 0.0
        across = (0.28 if not flat else 0.14) * reach * math.sin(2.7 * i + m.seed) if i else 0.0
        at = (
            along * math.cos(run) - across * math.sin(run),
            along * math.sin(run) + across * math.cos(run),
        )
        high = main if i == 0 else max(rest, 0.3 * main) * (1 - 0.13 * (i % 4))
        k = 1.0 if i == 0 else 0.55 + 0.1 * ((i * 3 + m.seed) % 5)
        size = (1.5 * k * w, (0.9 if flat else 0.7) * k * w)
        if high > 0.1:
            m.crag(
                c,
                size,
                0.0,
                high,
                "table" if flat else "low",
                at,
                run + 0.2 * (i % 3),
                min(wet, high),
                i,
            )
        if not flat or i % 2 == 0:
            m.surf((size[0] + 0.5, size[1] + 0.5), at, run + 0.2 * (i % 3), i)


def sand(m: Any, s: Any) -> None:
    """A sand that dries: a long low back of it, pale, the sea breaking along its edge."""
    main, _rest = head_now(s)
    extent = float(s.feature.extent_m or 60.0)
    a = min(0.5 * extent, 400.0)
    turn = 0.37 * (m.seed % 17)
    m.turn = turn
    m.crag("sand", (a, 0.4 * a), 0.0, main, "low", wet=0.0, n=26)
    m.surf((a, 0.4 * a))


def isle(m: Any, s: Any) -> None:
    """A small isle the grid has not: its ground by its height and its extent, grass on its top
    where it is big enough to hold any."""
    f = s.feature
    half = max(0.5 * float(f.extent_m or 60.0), 8.0)
    flat = f.height < 0.15 * half
    m.turn = 0.37 * (m.seed % 17)
    m.crag(
        "limestone" if m.stone == "ochre" else "rock",
        (half, 0.62 * half),
        0.0,
        f.height,
        "low" if flat else "dome",
        wet=min(0.8, 0.3 * f.height),
        n=26,
    )
    m.surf((half + 1, 0.62 * half + 1))


# ---------------------------------------------------------------------------
# Towns
# ---------------------------------------------------------------------------


def town(m: Any, s: Any, reach: float, most: int, high: float) -> None:
    """A town on its hill by the water, suggested and not surveyed: plain houses in rows that run
    along the slope, thick by the shore and about the town's place and thinner up the hill and
    outward, each on the ground as it is drawn there; its churches and castles are entries of
    their own. Where a house stands, and how many, is judgement: the entry gives one place."""

    def chance(i: int, j: int, k: int) -> float:
        x = math.sin(12.9898 * i + 78.233 * j + 37.719 * k + m.seed) * 43758.5453
        return x - math.floor(x)

    walls: dict[str, list[tuple[float, ...]]] = {"white": [], "granite": [], "limestone": []}
    places = []
    n = int(reach / 15.0)
    for i in range(-n, n + 1):
        for j in range(-n, n + 1):
            x = 15.0 * i + 6.0 * (chance(i, j, 1) - 0.5)
            y = 15.0 * j + 6.0 * (chance(i, j, 2) - 0.5)
            out, g = math.hypot(x, y) / reach, m.land(x, y)
            if out > 1.0 or not 1.5 < g < high:
                continue
            keep = 1.25 - 0.9 * out - 0.5 * (g / high)  # thick by the water and about its place
            if chance(i, j, 3) < keep:
                places.append((chance(i, j, 3) - keep, x, y, g, i, j))
    for _, x, y, g, i, j in sorted(places)[:most]:
        up, over = m.land(x + 12, y) - m.land(x - 12, y), m.land(x, y + 12) - m.land(x, y - 12)
        if max(abs(up), abs(over)) > 20.0:
            continue  # a cliff
        turn = math.atan2(over, up) + math.pi / 2 + 0.25 * (chance(i, j, 4) - 0.5)
        long, wide = 8.0 + 7.0 * chance(i, j, 5), 5.5 + 2.0 * chance(i, j, 6)
        foot = max(g - 0.5 * max(abs(up), abs(over)) - 0.5, 0.2)  # and none in the sea
        eaves = g + (5.0 if chance(i, j, 7) < 0.7 else 7.6)
        which = ("white", "granite", "limestone")[int(2.999 * chance(i, j, 8))]
        walls[which].append((x, y, long, wide, foot, eaves, turn))
    for wall, rows in walls.items():
        m.houses(wall, _roof(m), rows)


# ---------------------------------------------------------------------------
# Which entry is drawn by which
# ---------------------------------------------------------------------------

_L = tower_light
LIGHTS: dict[str, tuple[Any, dict[str, Any]]] = {
    # the Channel and the west
    "eddystone": (smeaton, {}),
    "longships-light": (_L, {"sea_rock": 13.0, "r": 3.2, "c": "granite"}),
    "casquets-lights": (
        several,
        {"places": [(-20, -7), (18, -9), (2, 14)], "sea_rock": 19.0, "r": 2.7},
    ),
    "st-agnes-light": (_L, {"c": "white", "r": 4.6, "tall": 21.0, "lamp": 2.1, "every": 60.0}),
    "lizard-lights": (
        several,
        {
            "places": [(-32, 0), (32, 0)],
            "plan": "octagon",
            "c": "white",
            "turn": math.radians(281.25),
            "tall": 19.0,
        },
    ),
    "portland-high-light": (_L, {"c": "white", "tall": 16.0}),
    "portland-low-light": (_L, {"c": "white", "tall": 20.0, "r": 3.8}),
    "needles-cliff-light": (_L, {"c": "white", "tall": 9.0, "least": 6.0, "r": 2.6}),
    "hurst-light": (_L, {"c": "white", "tall": 18.0}),
    "south-foreland-upper-light": (_L, {"plan": "square", "c": "white", "tall": 14.0}),
    "south-foreland-lower-light": (_L, {"plan": "square", "c": "white", "tall": 12.0}),
    "north-foreland-light": (
        _L,
        {"plan": "octagon", "c": "brick", "r": 5.0, "tall": 21.0, "stages": 2},
    ),
    "dungeness-light": (_L, {"c": "red", "tall": 36.0, "r": 4.2, "lamp": 1.7}),
    "owers-light": (light_vessel, {"lamps": 1}),
    "north-goodwin-light": (light_vessel, {"lamps": 3}),
    "boulogne-mast-light": (mast_light, {}),
    "ailly-light": (_L, {"plan": "square", "c": "limestone", "fire": True, "tall": 24.0}),
    "la-heve-lights": (
        several,
        {
            "places": [(0, -46), (0, 46)],
            "plan": "square",
            "c": "limestone",
            "turn": 0.6,
            "tall": 20.0,
        },
    ),
    "barfleur-light": (_L, {"c": "granite", "tall": 28.0, "r": 4.0, "stages": 2}),
    "frehel-light": (_L, {"c": "granite", "tall": 15.0, "r": 4.4}),
    "stiff-light": (
        several,
        {"places": [(-3.1, 0), (3.6, 0)], "c": "granite", "r": 3.6, "tall": 32.0},
    ),
    "st-mathieu-light": (abbey_light, {}),
    # Biscay
    "baleines-light": (_L, {"c": "limestone", "fire": True, "r": 4.2, "tall": 28.0}),
    "chassiron-light": (two_fires, {}),
    "cordouan-light": (cordouan, {}),
    "igueldo-light": (_L, {"c": "white", "tall": 14.0, "r": 3.8}),
    "hercules-light": (hercules, {}),
    # Portugal and the south
    "senhora-da-luz-light": (_L, {"plan": "square", "c": "white", "tall": 12.0}),
    "carvoeiro-light": (_L, {"plan": "square", "c": "white", "tall": 22.0}),
    "roca-light": (_L, {"plan": "square", "c": "white", "tall": 18.0}),
    "guia-light": (_L, {"plan": "octagon", "c": "white", "tall": 24.0}),
    "sao-juliao-light": (_L, {"plan": "square", "c": "limestone", "tall": 20.0, "house": False}),
    "bugio-light": (_L, {"plan": "round", "c": "limestone", "tall": 24.0, "house": False}),
    "espichel-light": (_L, {"plan": "octagon", "c": "white", "tall": 30.0, "stages": 2}),
    "st-vincent-convent-light": (convent_light, {}),
    "san-sebastian-light": (_L, {"c": "ochre", "r": 5.2, "tall": 36.0, "stages": 2}),
    # the Mediterranean
    "malaga-mole-light": (
        _L,
        {"c": "white", "tall": 10.0, "least": 7.0, "r": 2.4, "house": False, "lamp": 1.0},
    ),
    "barcelona-lantern": (
        _L,
        {"plan": "square", "c": "ochre", "tall": 24.0, "r": 4.0, "stages": 2, "house": False},
    ),
    "port-vendres-light": (fort_light, {"form": "square", "size": 30.0, "plan": "square"}),
    "cette-light": (fort_light, {"form": "octagon", "size": 32.0}),
    "marseille-light": (_L, {"c": "limestone", "tall": 26.0, "r": 4.2, "house": False}),
    "genoa-lanterna": (genoa, {}),
    "leghorn-light": (stepped_light, {"rock": 2.6}),
    "porto-pi-light": (_L, {"plan": "square", "c": "ochre", "tall": 32.0, "r": 3.6, "stages": 3}),
    "algiers-lantern": (
        fort_light,
        {"form": "octagon", "size": 46.0, "plan": "octagon", "c": "white", "wall": 13.0},
    ),
    "messina-light": (fort_light, {"form": "square", "size": 30.0, "plan": "square", "c": "ochre"}),
    "faro-light": (_L, {"c": "white", "tall": 20.0, "r": 4.4}),
    "palermo-light": (_L, {"plan": "square", "c": "ochre", "tall": 20.0, "r": 4.0, "house": False}),
    "colombaia-light": (
        fort_light,
        {
            "form": "octagon",
            "size": 34.0,
            "plan": "octagon",
            "c": "ochre",
            "wall": 9.0,
            "rock": "sea",
        },
    ),
    "girgenti-light": (_L, {"c": "ochre", "tall": 12.0, "r": 3.0, "house": False}),
    "civita-vecchia-light": (
        _L,
        {"c": "ochre", "tall": 25.0, "r": 4.4, "stages": 2, "house": False},
    ),
    "anzio-mole-light": (
        fort_light,
        {"form": "square", "size": 24.0, "plan": "square", "wall": 4.5},
    ),
    "naples-lanterna": (vent_light, {}),
}

_T, _C, _B = watch_tower, square_castle, bastioned
BUILDINGS: dict[str, tuple[Any, dict[str, Any]]] = {
    # towers
    "lorient-tower": (
        _T,
        {"plan": "round", "c": "granite", "r": 3.4, "tall": 30.0, "batter": 0.24},
    ),
    "la-lanterne": (lantern_tower, {}),
    "sainte-barbe-tower": (_T, {"plan": "square", "r": 3.4, "tall": 16.0}),
    "san-sebastian-gomera-tower": (
        _T,
        {"plan": "round", "c": "ochre", "r": 4.6, "tall": 15.0, "teeth": True},
    ),
    "salou-tower": (_T, {"plan": "round", "r": 4.2, "broken": True}),
    "round-tower-portsmouth": (mortella, {"r": 9.0, "c": "limestone"}),
    "ashey-down-tower": (obelisk, {"c": "white"}),
    "calais-tour-du-guet": (belfry, {"tall": 38.0}),
    "st-catherines-oratory": (oratory, {}),
    "mont-saint-michel": (abbey_mount, {}),
    "tour-solidor": (three_lobed, {}),
    "mount-batten": (mortella, {"r": 7.0}),
    "tour-du-tampan": (_T, {"plan": "square", "r": 5.0, "tall": 20.0, "box": True}),
    "tour-st-louis": (_T, {"plan": "square", "r": 5.0, "tall": 20.0, "teeth": True, "box": True}),
    "grosse-tour": (round_keep, {"r": 27.0, "tall": 20.0}),
    "villefranche-lighthouse": (_T, {"plan": "round", "c": "white", "r": 3.6, "tall": 24.0}),
    "pisa-tower": (pisa, {}),
    "marzocco-tower": (
        _T,
        {"plan": "octagon", "c": "marble", "r": 6.0, "tall": 54.0, "batter": 0.05, "box": True},
    ),
    "meloria-tower": (arches, {}),
    "mortella-tower": (mortella, {}),
    "fornali-tower": (_T, {"plan": "round", "r": 4.6, "tall": 14.0, "broken": True}),
    "longo-sardo-tower": (round_keep, {"r": 9.5, "tall": 14.0, "inner": False}),
    "mers-el-kebir-linterna": (_T, {"plan": "square", "r": 3.0, "tall": 24.0, "teeth": True}),
    "tower-of-hassan": (hassan, {}),
    "clerigos-tower": (clerigos, {}),
    "belem-tower": (belem, {}),
    "torre-del-oro": (_T, {"plan": "round", "r": 7.0, "tall": 15.0}),
    "torre-de-la-higuera": (fallen, {}),
    "torregorda": (_T, {"plan": "round", "r": 4.6, "tall": 14.0}),
    "torre-cavallo": (_T, {"plan": "square", "r": 4.0, "tall": 14.0}),
    "torre-bermeja": (_T, {"plan": "round", "r": 3.8, "tall": 13.0}),
    "barrosa-tower": (_T, {"plan": "round", "r": 3.8, "tall": 15.0}),
    "torre-blanca-conil": (
        _T,
        {"plan": "round", "c": "white", "r": 3.8, "tall": 11.0, "broken": True},
    ),
    "castilobos-tower": (_T, {"plan": "square", "r": 3.2, "tall": 12.0}),
    "pena-tower": (_T, {"plan": "square", "r": 3.2, "tall": 14.0}),
    "fiumicino-tower": (_T, {"plan": "square", "r": 5.0, "tall": 20.0, "box": True}),
    "torre-san-michele": (_T, {"plan": "octagon", "r": 10.0, "tall": 20.0, "batter": 0.1}),
    "torre-orlando": (round_keep, {"c": "marble", "r": 14.7, "tall": 15.0, "inner": False}),
    "torre-grande": (redoubt, {}),
    # churches
    "palma-cathedral": (
        great_church,
        {"c": "ochre", "buttressed": True, "long": 110.0, "tall": 62.0},
    ),
    "larmor-tower": (parish, {"c": "granite", "tall": 30.0, "teeth": False, "pinnacles": False}),
    "st-gildas-steeple": (breton_steeple, {"tall": 36.0}),
    "batz-steeple": (
        _T,
        {"plan": "square", "c": "granite", "r": 4.4, "tall": 58.0, "batter": 0.06, "box": True},
    ),
    "guerande-steeple": (breton_steeple, {"tall": 60.0}),
    "st-palais-steeple": (parish, {"c": "limestone", "spire": True}),
    "soulac-church": (parish, {"c": "limestone", "teeth": False, "pinnacles": False}),
    "santa-catalina-gijon": (chapel, {"c": "limestone"}),
    "merced-tower": (great_church, {"towers": "one", "long": 46.0, "tall": 42.0, "least": 24.0}),
    "chichester-cathedral": (
        great_church,
        {
            "c": "limestone",
            "towers": "middle",
            "spire": True,
            "tall": 85.0,
            "long": 110.0,
            "least": 70.0,
        },
    ),
    "dunkirk-belfry": (belfry, {"tall": 58.0}),
    "notre-dame-du-salut": (chapel, {"c": "limestone", "tower": True, "tall": 18.0}),
    "notre-dame-de-grace": (chapel, {"c": "limestone", "tower": True, "tall": 16.0}),
    "stoke-fleming-church": (parish, {"tall": 27.0}),
    "wyke-regis-church": (parish, {"c": "limestone", "tall": 24.0}),
    "st-malo-church": (
        great_church,
        {"c": "granite", "towers": "middle", "spire": False, "tall": 52.0, "long": 60.0},
    ),
    "st-keverne-church": (parish, {"spire": True, "tall": 26.0, "least": 18.0}),
    "mawnan-church": (parish, {"tall": 18.0, "least": 13.0}),
    "falmouth-church": (parish, {"tall": 22.0, "pinnacles": False}),
    "st-budock-church": (parish, {"tall": 18.0, "least": 13.0}),
    "rame-church": (parish, {"spire": True, "tall": 22.0, "tower_w": 4.6}),
    "maker-tower": (parish, {"tall": 24.0}),
    "roscoff-church": (breton_steeple, {"domes": True, "tall": 42.0}),
    "batz-church": (
        parish,
        {"c": "granite", "teeth": False, "pinnacles": False, "tall": 18.0, "least": 10.0},
    ),
    "batz-st-pol": (chapel, {"c": "granite"}),
    "st-pol-de-leon": (breton_steeple, {"twin": True, "tall": 56.0, "least": 40.0}),
    "notre-dame-du-mai": (chapel, {}),
    "la-garoupe-chapel": (chapel, {"c": "ochre", "tower": True, "tall": 18.0}),
    "montenero": (convent, {"long": 50.0, "dome": True}),
    "valencia-cathedral": (
        great_church,
        {"c": "ochre", "towers": "aside", "long": 90.0, "tall": 52.0},
    ),
    "sao-miguel-o-anjo": (chapel, {"c": "granite", "dome": True, "tall": 11.0}),
    "nazare-church": (convent, {"long": 34.0, "towers": 2}),
    "mafra": (mafra, {}),
    "espichel-church": (convent, {"long": 60.0, "towers": 2}),
    "st-vincent-convent": (convent, {}),
    "regla": (convent, {"long": 44.0, "c": "ochre"}),
    "santa-catalina-tarifa": (chapel, {}),
    "camaldoli": (convent, {"long": 70.0}),
    # castles, citadels and forts
    "angra-citadel": (_B, {"n": 5, "r": 110.0}),
    "ivica-castle": (crag_castle, {"size": 120.0, "church": True}),
    "bellver-castle": (round_hilltop, {}),
    "st-philip-castle": (ruin, {"size": 90.0}),
    "algiers-lighthouse-battery": (
        sea_fort,
        {"form": "round", "r": 30.0, "c": "white", "tall": 21.0},
    ),
    "emperors-fort": (_C, {"size": 90.0, "c": "white", "keep": True, "round_towers": True}),
    "matifou-castle": (_B, {"n": 6, "r": 40.0, "c": "white"}),
    "port-louis-citadel": (_B, {"n": 4, "r": 75.0, "wall": 10.0}),
    "palais-castle": (_B, {"n": 4, "r": 90.0, "wall": 14.0}),
    "fouras": (crag_castle, {"size": 60.0, "round_towers": False, "c": "limestone"}),
    "socoa-fort": (round_keep, {"r": 8.0, "tall": 16.0, "tops": "tile"}),
    "mota-castle": (_C, {"size": 44.0}),
    "san-anton-castle": (sea_fort, {"form": "star", "r": 24.0, "c": "granite"}),
    "castle-of-naos": (
        _C,
        {"size": 18.0, "keep": False, "rock": True, "tall": 14.0, "least": 7.0, "teeth": False},
    ),
    "tamarit": (crag_castle, {"size": 60.0, "church": True, "round_towers": False}),
    "montjuic": (_B, {"n": 4, "r": 120.0, "wall": 11.0, "keep": "square"}),
    "southsea-castle": (_C, {"size": 34.0, "keep": True, "tall": 14.0, "c": "limestone"}),
    "portchester-castle": (portchester, {}),
    "dover-castle": (dover, {}),
    "walmer-castle": (kings_fort, {"lobes": 4, "r": 13.0}),
    "deal-castle": (kings_fort, {"lobes": 6, "r": 15.0}),
    "sandown-castle": (kings_fort, {"lobes": 4, "r": 13.0}),
    "dieppe-castle": (_C, {"round_towers": True, "size": 54.0, "keep": False}),
    "portland-castle": (kings_fort, {"lobes": 2, "r": 12.0, "c": "limestone"}),
    "hurst-castle": (kings_fort, {"lobes": 3, "r": 14.0}),
    "castle-cornet": (crag_castle, {"size": 130.0}),
    "elizabeth-castle": (crag_castle, {"size": 130.0}),
    "mont-orgueil": (crag_castle, {"size": 100.0}),
    "fort-royal-st-malo": (sea_fort, {"form": "horn", "r": 22.0}),
    "fort-la-latte": (crag_castle, {"size": 60.0, "towers": 4}),
    "pendennis-castle": (pendennis, {}),
    "st-mawes-castle": (st_mawes, {}),
    "plymouth-citadel": (_B, {"n": 5, "r": 130.0, "wall": 12.0}),
    "st-michaels-mount": (island_mount, {}),
    "star-castle": (star_castle, {}),
    "chateau-du-taureau": (sea_fort, {"form": "oval", "r": 15.0, "tower": 3.0}),
    "fort-brescou": (sea_fort, {"form": "star", "r": 30.0, "tower": 5.0, "c": "black"}),
    "tour-de-bouc": (fort_light, {"form": "star", "size": 70.0, "plan": "square", "c": "white"}),
    "chateau-d-if": (chateau_dif, {}),
    "notre-dame-de-la-garde": (chapel_fort, {}),
    "fort-balaguier": (round_keep, {"r": 10.0, "tall": 14.0}),
    "fort-eguillette": (_C, {"size": 20.0, "keep": True, "tall": 12.0, "least": 8.0}),
    "fort-lamalgue": (_B, {"n": 4, "r": 110.0}),
    "bregancon": (crag_castle, {"size": 60.0}),
    "porquerolles-castle": (round_keep, {"r": 11.0, "tall": 18.0}),
    "ste-marguerite-fort": (_B, {"n": 4, "r": 90.0}),
    "nice-castle-hill": (ruin, {"size": 80.0}),
    "mont-alban-fort": (_C, {"size": 40.0, "keep": False}),
    "villefranche-citadel": (_B, {"n": 4, "r": 70.0, "wall": 11.0}),
    "rosas-citadel": (_B, {"n": 5, "r": 130.0, "wall": 7.0}),
    "trinidad-castle": (_B, {"n": 4, "r": 38.0, "wall": 9.0}),
    "la-scola": (_C, {"size": 18.0, "rock": True, "keep": False, "tall": 14.0, "least": 8.0}),
    "lerici": (crag_castle, {"size": 54.0, "round_towers": False}),
    "forte-falcone": (_B, {"n": 4, "r": 65.0}),
    "porto-longone": (_B, {"n": 5, "r": 100.0}),
    "ajaccio-citadel": (_B, {"n": 4, "r": 75.0}),
    "loo-rock": (sea_fort, {"form": "square", "r": 15.0, "tall": 11.0}),
    "funchal-citadel": (_B, {"n": 4, "r": 45.0, "c": "redrock"}),
    "fuengirola-castle": (_C, {"size": 60.0, "keep": False}),
    "mers-el-kebir-castle": (_B, {"n": 4, "r": 100.0, "wall": 13.0}),
    "murviedro": (ruin, {"size": 200.0, "tall": 18.0}),
    "santa-barbara-castle": (crag_castle, {"size": 120.0, "c": "white", "round_towers": False}),
    "bugio": (round_keep, {"r": 30.0, "tall": 15.0, "c": "limestone"}),
    "castelo-sao-jorge": (_C, {"size": 56.0}),
    "outao": (round_keep, {"r": 12.0, "tall": 20.0}),
    "sao-filipe": (_B, {"n": 6, "r": 60.0, "wall": 11.0}),
    "sao-juliao": (_B, {"n": 5, "r": 110.0, "wall": 13.0}),
    "puntales": (_B, {"n": 4, "r": 34.0, "wall": 6.0}),
    "st-elmo": (_B, {"n": 4, "r": 100.0, "keep": "round", "wall": 10.0, "c": "limestone"}),
    "fort-ricasoli": (_B, {"n": 6, "r": 140.0, "wall": 11.0, "c": "limestone"}),
    "manoel-lazaretto": (_B, {"n": 4, "r": 85.0, "wall": 11.0, "c": "limestone"}),
    "fort-chambray": (_B, {"n": 5, "r": 110.0, "c": "limestone"}),
    "maniace": (_C, {"size": 51.0, "round_towers": True, "keep": False, "tall": 18.0}),
    "messina-citadel": (_B, {"n": 5, "r": 150.0, "wall": 9.0}),
    "scylla": (crag_castle, {"size": 70.0}),
    "colombaia": (sea_fort, {"form": "round", "r": 20.0, "tower": 17.0, "tall": 32.0}),
    "pantelleria-town": (_C, {"size": 40.0, "c": "black"}),
    "lampedusa-castle": (_C, {"size": 24.0, "keep": True}),
    "sancti-petri-castle": (_C, {"size": 30.0, "rock": True, "least": 12.0}),
    "tabarka-castle": (crag_castle, {"size": 70.0, "towers": 5}),
    "la-goletta": (_B, {"n": 6, "r": 70.0}),
    "cagliari-castle": (
        crag_castle,
        {"size": 170.0, "c": "white", "round_towers": False, "church": True},
    ),
    "civita-vecchia-castle": (
        _C,
        {"size": 86.0, "round_towers": True, "keep": False, "tall": 26.0},
    ),
    "baia-castle": (crag_castle, {"size": 90.0, "round_towers": False}),
    "sant-elmo": (_B, {"n": 6, "r": 95.0, "wall": 18.0}),
    "castel-nuovo": (
        _C,
        {
            "size": 66.0,
            "round_towers": True,
            "keep": False,
            "c": "black",
            "tall": 36.0,
            "least": 26.0,
        },
    ),
    "castel-dell-ovo": (sea_fort, {"form": "horn", "r": 55.0, "tower": 6.0, "tall": 24.0}),
    "rovigliano": (round_keep, {"r": 12.0, "tall": 14.0}),
    "ischia-castle": (crag_castle, {"size": 120.0, "church": True}),
    # beacons, the mill, the sea marks
    "coubre-wooden-tower": (timber_tower, {}),
    "brehon": (pyramid_rock, {}),
    "st-martins-daymark": (obelisk, {}),
    "peninnis-mill": (windmill, {}),
    "golden-farm": (farm, {}),
    "st-helens-sea-mark": (white_tower, {}),
    "pedestal-rock": (pedestal, {}),
    "st-peters-dome": (great_dome, {}),
    "paestum": (temples, {}),
}

DANGERS: dict[str, tuple[Any, dict[str, Any]]] = {
    "formigas": (rocks, {"n": 9, "form": "ridge", "c": "black", "wide": 24.0}),
    "pierre-percee": (rocks, {"n": 3, "form": "ridge"}),
    "santa-clara-island": (isle, {}),
    "mouro-island": (rocks, {"form": "table", "wide": 42.0, "c": "limestone"}),
    "santa-marina-island": (isle, {}),
    "aguillones": (rocks, {"n": 7, "form": "cone", "c": "black"}),
    "aiguille-detretat": (rocks, {"form": "cone", "c": "chalk", "wide": 15.0}),
    "the-blackstone-dartmouth": (rocks, {"c": "black", "form": "ridge"}),
    "thatcher-rock": (rocks, {"form": "cone", "c": "limestone", "wide": 48.0}),
    "old-harry": (
        rocks,
        {"n": 2, "form": "stack", "c": "chalk", "wide": 9.0, "spread": 30.0, "ratio": 0.7},
    ),
    "the-needles": (
        rocks,
        {"n": 4, "form": "ridge", "c": "chalk", "wide": 20.0, "spread": 105.0, "ratio": 0.85},
    ),
    "ortac": (rocks, {"form": "stack", "wide": 24.0}),
    "les-etacs": (rocks, {"n": 5, "form": "stack", "wide": 26.0, "ratio": 0.8}),
    "la-corbiere": (rocks, {"n": 4, "form": "dome", "c": "redrock", "wide": 24.0}),
    "la-conchee": (sea_fort, {"form": "oval", "r": 20.0, "tall": 11.0, "c": "granite"}),
    "gull-rock-nare": (rocks, {"form": "ridge", "wide": 52.0}),
    "the-brisons": (rocks, {"n": 2, "form": "ridge", "wide": 42.0, "spread": 90.0, "ratio": 0.9}),
    "bishop-rock": (rocks, {"form": "cone", "wide": 9.0}),
    "crim-rocks": (rocks, {"n": 4, "form": "cone", "wide": 9.0}),
    "great-minalto": (rocks, {"n": 3, "form": "ridge", "wide": 34.0}),
    "great-mincarlo": (rocks, {"n": 2, "form": "ridge", "wide": 42.0}),
    "pierres-noires": (rocks, {"n": 2, "form": "dome", "c": "black", "wide": 30.0, "ratio": 0.9}),
    "le-four": (rocks, {"form": "dome", "c": "black", "wide": 26.0}),
    "la-helle": (rocks, {"form": "cone", "wide": 13.0, "lean": 0.6}),
    "les-moines": (rocks, {"n": 5, "form": "cone"}),
    "toulinguet": (rocks, {"form": "stack", "wide": 40.0}),
    "tas-de-pois": (rocks, {"n": 6, "form": "cone", "wide": 34.0, "ratio": 0.75, "spread": 120.0}),
    "la-parquette": (rocks, {"form": "low", "wide": 12.0}),
    "pierre-blanche-bas": (rocks, {"form": "low", "c": "chalk", "wide": 9.0}),
    "les-triagoz": (rocks, {"n": 6, "form": "dome", "c": "redrock"}),
    "la-vieille": (rocks, {"n": 4, "form": "stack"}),
    "tevennec": (rocks, {"n": 3, "form": "ridge", "wide": 36.0}),
    "the-brothers": (rocks, {"n": 2, "form": "cone", "wide": 13.0, "spread": 50.0, "ratio": 0.9}),
    "fourmigues-giens": (rocks, {"n": 4, "form": "ridge"}),
    "sarranier": (rocks, {"n": 2, "form": "dome", "wide": 24.0, "ratio": 0.9}),
    "la-fourmigue-golfe-juan": (rocks, {"form": "ridge", "c": "black", "long": 1.6}),
    "hormigas": (rocks, {"n": 6, "form": "low"}),
    "formiche-di-grosseto": (
        rocks,
        {"n": 3, "form": "table", "wide": 48.0, "spread": 120.0, "ratio": 0.8},
    ),
    "paganetto-rocks": (rocks, {"n": 4, "form": "dome", "wide": 1.0}),
    "mezzo-passo-rocks": (rocks, {"n": 2, "form": "low", "c": "black", "wide": 4.0}),
    "barrettini": (rocks, {"n": 4, "form": "table", "wide": 55.0, "c": "granite"}),
    "the-monks-maddalena": (rocks, {"n": 6, "form": "low"}),
    "sail-rock": (rocks, {"form": "cone", "wide": 17.0, "lean": 0.7}),
    "leixoes": (rocks, {"n": 7, "form": "ridge"}),
    "estelas": (rocks, {"n": 8, "form": "stack", "c": "redrock", "wide": 24.0}),
    "farilhao-grande": (
        rocks,
        {"n": 2, "form": "dome", "c": "redrock", "wide": 75.0, "ratio": 0.35},
    ),
    "porcelli-milazzo": (rocks, {"n": 4, "form": "cone"}),
    "galita-dogs": (rocks, {"n": 3, "form": "dome", "wide": 40.0, "spread": 115.0, "ratio": 0.85}),
    "catalano-rock": (rocks, {"form": "stack", "c": "black", "wide": 14.0}),
    "toro-islet": (rocks, {"form": "stack", "wide": 100.0}),
    "formica-di-burano": (rocks, {"form": "table", "wide": 34.0}),
    "la-botte": (rocks, {"form": "cone", "wide": 14.0}),
    "the-casquets": (rocks, {"n": 7, "form": "stack", "wide": 26.0}),
    "roches-douvres": (rocks, {"n": 8, "form": "dome", "wide": 20.0}),
    "les-dirouilles": (rocks, {"n": 2, "form": "cone"}),
    "les-ecrehous": (rocks, {"n": 7, "form": "low", "wide": 24.0}),
    "les-minquiers": (rocks, {"n": 8, "form": "low", "wide": 20.0}),
    "the-cardinals": (rocks, {"n": 6, "form": "dome"}),
    "les-poulains": (rocks, {"n": 6, "form": "stack", "ratio": 0.5}),
    "the-monks-corsica": (rocks, {"n": 7, "form": "ridge", "c": "black"}),
    "crow-rock": (rocks, {"n": 3, "form": "cone", "spread": 7.0, "wide": 5.0}),
    "portman-rock": (rocks, {"form": "low", "c": "chalk", "wide": 9.0}),
    "pierre-au-vrach": (rocks, {"form": "ridge", "long": 1.5, "wide": 5.0}),
    "kimmeridge-ledges": (ledge, {"n": 8, "flat": True}),
    "les-trois-grunes": (ledge, {"n": 9}),
    "violet-bank": (ledge, {"n": 12, "flat": True}),
    "the-manacles": (rocks, {"n": 8, "form": "cone", "wide": 7.0}),
    "seven-stones": (rocks, {"n": 7, "form": "low", "wide": 9.0}),
}
# the sands that dry, and the banks the entries call so
DANGERS |= dict.fromkeys(
    (
        "laverdin",
        "le-four-croisic",
        "santander-bank",
        "north-goodwin",
        "goodwin-trinity-bay-head",
        "goodwin-callipers",
        "south-goodwin",
        "south-sand-head",
        "the-splinter",
        "the-amfar",
    ),
    (sand, {}),
)

# the trial of a town (the lead, 1 January 2027): one, for the owner to say yes or no to by looking
TOWNS: dict[str, tuple[Any, dict[str, Any]]] = {
    "falmouth-town": (town, {"reach": 400.0, "most": 320, "high": 42.0}),
}

# what is not drawn, and why: each wants something of its entry (the builder's list), or is no thing
# that stands
UNDRAWN: dict[str, str] = {
    "genoa-new-mole": "a mole: no length and no direction",
    "genoa-old-mole": "a mole: no length and no direction",
    "old-mole": "a mole: no direction",
    "new-mole": "a mole: no length and no direction",
    "palermo-mole": "a mole: no direction; its light is drawn",
    "charybdis": "water, and nothing that stands",
    "roche-piguet": "a rock that covers, held as a mark: no figure for its head against the tide",
}

PLAIN = {
    "light": (tower_light, {}),
    "tower": (watch_tower, {}),
    "church": (parish, {}),
    "castle": (square_castle, {}),
    "beacon": (obelisk, {}),
    "mill": (windmill, {}),
    "mark": (obelisk, {}),
    "rock": (rocks, {}),
    "ledge": (ledge, {}),
    "drying": (rocks, {"form": "low"}),
    "island": (isle, {}),
}


def compose(m: Any, s: Any) -> None:
    """The model of a thing in sight laid in `m`: by its own entry in the tables, else its plain
    kind."""
    f = s.feature
    draw, particulars = (
        LIGHTS.get(f.id)
        or BUILDINGS.get(f.id)
        or DANGERS.get(f.id)
        or TOWNS.get(f.id)
        or PLAIN[f.kind]
    )
    draw(m, s, **particulars)
