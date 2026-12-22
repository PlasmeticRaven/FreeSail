"""A bounded reader for the land's height model (package 147): one tile of Copernicus DEM
GLO-30 Public, the Copernicus WorldDEM-30, as its open bucket serves it.

A downloaded tile is untrusted data. This reader takes only the layout the bucket's readme
gives and the pilot measured, and refuses anything else in words (`Refused`):

- a classic little-endian TIFF (`II*\\0`), not BigTIFF, at most `MAX_BYTES`;
- of its directory, only the tags read are unpacked, each to the count its meaning allows
  (one value, a scale's three, a tie point's six, a few dozen GeoKeys, and the tiles' offsets
  and counts exactly as many as its own width and tile sizes make), so no tag of a file
  costs more than the file's own bytes;
- one band (samples per pixel 1) of 32-bit IEEE floats (bits 32, sample format 3);
- DEFLATE (compression 8) with the floating-point predictor (3), in tiles;
- pixel-is-point (the GeoKey raster type 2), the first sample's centre on the tile's
  north-west corner, the samples on whole arc-seconds north and south;
- 3,600 rows by 3,600, 2,400 or 1,800 columns (the bucket's widths by latitude: 1", 1.5" and
  2" east and west), unless the caller states another shape;
- every offset and count inside the file, and every tile's inflated length exactly its size.

It uses the standard library's `struct` and `zlib` and numpy alone: nothing a file holds is
run, and no library that interprets formats is handed the file. The values are not trusted
either: a sample is a height in metres above the EGM2008 geoid, and the sea's tiles are
absent (the readme: take 0 there).
"""

from __future__ import annotations

import math
import struct
import zlib
from dataclasses import dataclass
from pathlib import Path

import numpy as np

# the largest of the bucket's tiles is 27.7 MB (the lead's reader, package 147); a margin
MAX_BYTES = 40_000_000
ROWS = 3600
WIDTHS = (3600, 2400, 1800)
MAX_TAGS = 64
MAX_TILE_SAMPLES = 1024 * 1024
# a tile's side: the bucket's are 1,024 square. Bounding each side (not only the area) bounds
# the padded image the tiles are laid into to less than one tile more than the image itself
MAX_TILE_SIDE = 1024

BUCKET_URL = "https://copernicus-dem-30m.s3.amazonaws.com"

# the tags read, and what each must hold
_IMAGE_WIDTH, _IMAGE_LENGTH = 256, 257
_BITS, _COMPRESSION, _SAMPLES, _PREDICTOR, _FORMAT = 258, 259, 277, 317, 339
_TILE_WIDTH, _TILE_LENGTH, _TILE_OFFSETS, _TILE_COUNTS = 322, 323, 324, 325
_PIXEL_SCALE, _TIEPOINT, _GEOKEYS = 33550, 33922, 34735
_REQUIRED = {_BITS: (32,), _COMPRESSION: (8,), _SAMPLES: (1,), _PREDICTOR: (3,), _FORMAT: (3,)}
_RASTER_TYPE_KEY, _PIXEL_IS_POINT = 1025, 2

_TYPE_SIZE = {1: 1, 2: 1, 3: 2, 4: 4, 5: 8, 11: 4, 12: 8, 16: 8}
# the tags read and the most values each may hold; the tiles' offsets and counts are read
# apart, to the count the image's own sizes make
_SINGLE = (_IMAGE_WIDTH, _IMAGE_LENGTH, _BITS, _COMPRESSION, _SAMPLES, _PREDICTOR, _FORMAT)
_MOST = {
    **{t: 1 for t in _SINGLE},
    _TILE_WIDTH: 1,
    _TILE_LENGTH: 1,
    _PIXEL_SCALE: 3,
    _TIEPOINT: 6,
    _GEOKEYS: 4 * 64,
}
_TYPE_FORMAT = {1: "B", 3: "H", 4: "I", 11: "f", 12: "d", 16: "Q"}


class Refused(ValueError):
    """A file this reader will not read, with the reason in words."""


def tile_name(south_deg: int, west_deg: int) -> str:
    """The bucket's name of the tile whose south-west corner is (south_deg, west_deg): its
    samples run from south_deg + 1 at the top row down to just above south_deg."""
    ns = "N" if south_deg >= 0 else "S"
    ew = "E" if west_deg >= 0 else "W"
    return f"Copernicus_DSM_COG_10_{ns}{abs(south_deg):02d}_00_{ew}{abs(west_deg):03d}_00_DEM"


def tile_url(name: str) -> str:
    return f"{BUCKET_URL}/{name}/{name}.tif"


@dataclass(frozen=True)
class DemTile:
    """One tile read: `values[row, col]` in metres, row 0 the northern edge's latitude,
    `north_deg` and `west_deg` its first sample's place, `col_sec` the step east and west."""

    values: np.ndarray
    north_deg: float
    west_deg: float
    col_sec: float


@dataclass(frozen=True)
class _Entry:
    """A directory entry: its type, its count of values, and where they start."""

    typ: int
    n: int
    start: int


def _entries(buf: bytes, offset: int, name: str) -> dict[int, _Entry]:
    """The directory's entries for the tags read, each checked to lie inside the file; the
    other tags are passed over unread."""
    if offset < 8 or offset + 2 > len(buf):
        raise Refused(f"{name}: the first directory lies outside the file")
    (count,) = struct.unpack_from("<H", buf, offset)
    if not 0 < count <= MAX_TAGS:
        raise Refused(f"{name}: a directory of {count} entries")
    if offset + 2 + 12 * count + 4 > len(buf):
        raise Refused(f"{name}: the directory runs past the end of the file")
    out: dict[int, _Entry] = {}
    for i in range(count):
        tag, typ, n, value = struct.unpack_from("<HHII", buf, offset + 2 + 12 * i)
        if tag not in _MOST and tag not in (_TILE_OFFSETS, _TILE_COUNTS):
            continue
        if typ not in _TYPE_SIZE:
            raise Refused(f"{name}: the tag {tag} has the type {typ}")
        size = _TYPE_SIZE[typ] * n
        start = offset + 2 + 12 * i + 8 if size <= 4 else value
        if start + size > len(buf):
            raise Refused(f"{name}: the tag {tag} points past the end of the file")
        out[tag] = _Entry(typ, n, start)
    return out


def _values(buf: bytes, entries: dict[int, _Entry], tag: int, most: int, name: str) -> tuple:
    """A tag's values, refused in words where it holds more than `most`."""
    e = entries.get(tag)
    if e is None:
        return ()
    if e.n > most:
        raise Refused(f"{name}: the tag {tag} holds {e.n} values, not at most {most}")
    if e.typ == 2:
        return (bytes(buf[e.start : e.start + e.n]),)
    if e.typ == 5:
        return struct.unpack_from("<" + "I" * (2 * e.n), buf, e.start)
    return struct.unpack_from("<" + _TYPE_FORMAT[e.typ] * e.n, buf, e.start)


def _one(tags: dict[int, tuple], tag: int, what: str) -> int:
    v = tags.get(tag)
    if not v or len(v) != 1:
        raise Refused(f"no single {what} (tag {tag})")
    return int(v[0])


def read_tile(path: Path, shape: tuple[int, int] | None = None) -> DemTile:
    """Read one tile, or refuse it. `shape` (rows, columns) states another shape than the
    bucket's, for a test's small file; without it the rows must be 3,600 and the columns one
    of the bucket's widths."""
    with open(path, "rb") as fh:
        # the file's size first, so a buffer is never laid out larger than the file
        size = fh.seek(0, 2)
        if size > MAX_BYTES:
            raise Refused(f"{path.name}: larger than {MAX_BYTES} bytes")
        fh.seek(0)
        buf = fh.read(size + 1)
    if len(buf) > MAX_BYTES:
        raise Refused(f"{path.name}: larger than {MAX_BYTES} bytes")
    if len(buf) < 8 or buf[:4] != b"II*\x00":
        raise Refused(f"{path.name}: not a classic little-endian TIFF")
    (first,) = struct.unpack_from("<I", buf, 4)
    try:
        entries = _entries(buf, first, path.name)
        tags = {tag: _values(buf, entries, tag, most, path.name) for tag, most in _MOST.items()}
    except struct.error as e:  # a field cut short: refused in words, as every other fault
        raise Refused(f"{path.name}: a directory cut short ({e})") from None
    for tag, want in _REQUIRED.items():
        if tags.get(tag) != want:
            raise Refused(f"{path.name}: the tag {tag} holds {tags.get(tag)}, not {want}")
    width = _one(tags, _IMAGE_WIDTH, "width")
    rows = _one(tags, _IMAGE_LENGTH, "length")
    if shape is None:
        if rows != ROWS or width not in WIDTHS:
            raise Refused(f"{path.name}: {rows} rows by {width} columns, not the bucket's")
    elif (rows, width) != tuple(shape):
        raise Refused(f"{path.name}: {rows} rows by {width} columns, not {shape}")
    tw = _one(tags, _TILE_WIDTH, "tile width")
    th = _one(tags, _TILE_LENGTH, "tile length")
    if (
        not 0 < tw <= MAX_TILE_SIDE
        or not 0 < th <= MAX_TILE_SIDE
        or tw * th > MAX_TILE_SAMPLES
        or tw % 16
        or th % 16
    ):
        raise Refused(f"{path.name}: tiles of {tw} by {th}")
    across, down = math.ceil(width / tw), math.ceil(rows / th)
    offsets = _values(buf, entries, _TILE_OFFSETS, across * down, path.name)
    counts = _values(buf, entries, _TILE_COUNTS, across * down, path.name)
    if len(offsets) != across * down or len(counts) != across * down:
        raise Refused(f"{path.name}: {len(offsets)} tiles listed for {across * down}")
    keys = tags.get(_GEOKEYS, ())
    raster = None
    for i in range(4, len(keys) - 3, 4):
        if keys[i] == _RASTER_TYPE_KEY:
            raster = keys[i + 3]
    if raster != _PIXEL_IS_POINT:
        raise Refused(f"{path.name}: the raster type is {raster}, not pixel-is-point")
    scale, tie = tags.get(_PIXEL_SCALE, ()), tags.get(_TIEPOINT, ())
    if len(scale) < 2 or len(tie) < 6:
        raise Refused(f"{path.name}: no pixel scale or tie point")
    row_sec, col_sec = scale[1] * 3600.0, scale[0] * 3600.0
    if abs(row_sec - 1.0) > 1e-6 or not 0.0 < col_sec <= 2.0 + 1e-6:
        raise Refused(f'{path.name}: samples {row_sec:.6f}" by {col_sec:.6f}"')
    west, north = float(tie[3]), float(tie[4])
    if abs(west - round(west)) > 1e-9 or abs(north - round(north)) > 1e-9:
        raise Refused(f"{path.name}: the first sample does not stand on a whole degree")
    out = np.empty((down * th, across * tw), dtype=np.float32)
    size = tw * th * 4
    for k, (off, n) in enumerate(zip(offsets, counts, strict=True)):
        if off < 8 or n <= 0 or off + n > len(buf):
            raise Refused(f"{path.name}: tile {k} lies outside the file")
        z = zlib.decompressobj()
        raw = z.decompress(buf[off : off + n], size + 1)
        if len(raw) != size or z.unconsumed_tail:
            raise Refused(f"{path.name}: tile {k} inflates to other than {size} bytes")
        b = np.frombuffer(raw, dtype=np.uint8).reshape(th, tw * 4)
        # the floating-point predictor undone: the bytes of a row differenced, then the
        # four byte planes, the most significant first
        b = np.cumsum(b, axis=1, dtype=np.uint8)
        v = np.ascontiguousarray(b.reshape(th, 4, tw).transpose(0, 2, 1)).view(">f4")
        r, q = divmod(k, across)
        out[r * th : (r + 1) * th, q * tw : (q + 1) * tw] = v.reshape(th, tw)
    values = out[:rows, :width]
    if not np.isfinite(values).all():
        raise Refused(f"{path.name}: a sample is not a finite number")
    return DemTile(np.ascontiguousarray(values), round(north), round(west), col_sec)


class DemMosaic:
    """The model's surface across several tiles of either width: bilinear between the
    samples, in arc-seconds of latitude and longitude; a place with no tile reads 0 (the
    sea's tiles are absent). Between a tile's last column and the next tile's first (and its
    last row and the first row of the tile to the south) the surface is read across the
    seam, from the neighbour's own samples at the same latitude (or along its own columns at
    the same longitude, the two widths differing across 50 N) where the neighbour is held;
    where it is not, the tile's own last column or row stands (package 147, 2b-i: the
    lead's reader of the data found the seam's samples repeated, up to 5.9 m off)."""

    def __init__(self, tiles: list[DemTile]):
        self.tiles: dict[tuple[int, int], DemTile] = {}
        for t in tiles:
            self.tiles[(int(t.north_deg), int(t.west_deg))] = t

    @classmethod
    def read(cls, paths: list[Path]) -> DemMosaic:
        return cls([read_tile(Path(p)) for p in paths])

    def at(self, lat_sec: np.ndarray | float, lon_sec: np.ndarray | float) -> np.ndarray:
        lat = np.asarray(lat_sec, dtype=float)
        lon = np.asarray(lon_sec, dtype=float)
        lat, lon = np.broadcast_arrays(lat, lon)
        out = np.zeros(lat.shape)
        north = np.ceil(lat / 3600.0 - 1e-12).astype(int)
        west = np.floor(lon / 3600.0).astype(int)
        for (n, w), t in self.tiles.items():
            sel = (north == n) & (west == w)
            if not sel.any():
                continue
            h = t.values.shape[0]
            x = lon[sel]
            r = n * 3600.0 - lat[sel]
            r0 = np.clip(np.floor(r).astype(int), 0, h - 1)
            fr = np.clip(r - r0, 0.0, 1.0)
            upper = self._along(t, n, w, r0, x)
            lower = upper.copy()
            inside = r0 + 1 < h
            if inside.any():
                lower[inside] = self._along(t, n, w, r0[inside] + 1, x[inside])
            south = self.tiles.get((n - 1, w))
            if south is not None and (~inside).any():
                lower[~inside] = self._along(
                    south, n - 1, w, np.zeros(int((~inside).sum()), int), x[~inside]
                )
            out[sel] = upper * (1 - fr) + lower * fr
        return out

    def _along(self, t: DemTile, n: int, w: int, rows: np.ndarray, lon: np.ndarray) -> np.ndarray:
        """A row of a tile read at longitudes (seconds), linear between its columns, across
        its eastern seam into the next tile's first column where that tile is held."""
        wd = t.values.shape[1]
        c = (lon - w * 3600.0) / t.col_sec
        c0 = np.clip(np.floor(c).astype(int), 0, wd - 1)
        fc = np.clip(c - c0, 0.0, 1.0)
        left = t.values[rows, c0]
        right = left.copy()
        inside = c0 + 1 < wd
        if inside.any():
            right[inside] = t.values[rows[inside], c0[inside] + 1]
        east = self.tiles.get((n, w + 1))
        if east is not None and (~inside).any():
            right[~inside] = east.values[rows[~inside], 0]
        return left * (1 - fc) + right * fc
