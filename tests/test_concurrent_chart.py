"""Concurrent chart readers in the road of Bas, independent of the server clock."""

from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

from freesail.api import viewer_coast
from freesail.world import chart
from freesail.world.geo import Position

BAS = Position(48.7356, -4.0160)


def _two_readers(read):
    with ThreadPoolExecutor(max_workers=2) as pool:
        a, b = pool.submit(read), pool.submit(read)
        return a.result(), b.result()


def test_the_depth_cache_keeps_one_entry_when_two_readers_load_the_same_tile(monkeypatch):
    c = chart.Chart("channel-west", chart.load_manifest())
    level = c.levels[0]
    load = chart.Tile.load
    both = Barrier(2, timeout=30)

    def together(path):
        tile = load(path)
        both.wait()
        return tile

    with monkeypatch.context() as m:
        m.setattr(chart.Tile, "load", staticmethod(together))
        a, b = _two_readers(lambda: level.tile_at(BAS.lat_deg, BAS.lon_deg))
    assert a is not None and b is not None
    assert len(level._order) == len(level._cache) == 1
    assert set(level._order) == set(level._cache)
    assert a is b


def test_a_tile_being_promoted_is_never_exposed_without_its_place_in_the_order():
    c = chart.Chart("channel-west", chart.load_manifest())
    level = c.levels[0]
    depth = c.tile_min_depth(BAS)
    assert depth is not None
    first = level._order[-1]
    assert level.tile_at(48.793, BAS.lon_deg) is not None
    second = level._order[-1]
    assert first != second

    class ObservedOrder(list):
        def remove(self, key):
            super().remove(key)
            # Inspect the exact gap that the other reader entered. No sleep or timing guess.
            assert key in level._cache and key not in self
            lock = getattr(level, "_cache_lock", None)
            assert lock is not None and lock.locked(), "an unprotected tile promotion"

    level._order = ObservedOrder(level._order)
    assert c.tile_min_depth(BAS) == depth
    assert level._order == [second, first]


def test_two_readers_of_one_height_tile_publish_it_once(monkeypatch):
    c = chart.Chart("channel-west", chart.load_manifest())
    layer = c.heights[0]
    name = next(iter(layer.paths))
    south, west = map(int, name.split("_"))
    ty = round((south + 90 * 3600) / layer.span_sec)
    tx = round((west + 180 * 3600) / layer.span_sec)
    decode = chart._read_heights_tile
    both = Barrier(2, timeout=30)

    def together(*args):
        array = decode(*args)
        both.wait()
        return array

    monkeypatch.setattr(chart, "_read_heights_tile", together)
    a, b = _two_readers(lambda: layer._array(ty, tx))
    assert a is not None and b is not None
    assert layer._order == [name]
    assert a is b is layer._cache[name]


def test_the_two_coast_readers_keep_one_block_when_both_miss(monkeypatch):
    c = chart.Chart("channel-west", chart.load_manifest())
    both = Barrier(2, timeout=30)

    def together(*args):
        both.wait()
        return (object(),)

    monkeypatch.setattr(viewer_coast, "_reader_block", together)
    a, b = _two_readers(lambda: viewer_coast._block(c, "1s", 2, 3))
    assert a is b
    assert list(viewer_coast._BLOCKS[c]) == [("1s", 2, 3)]
