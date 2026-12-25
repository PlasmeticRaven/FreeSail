"""A bounded reader for one GLO-30 tile: classic little-endian TIFF, one band of float32,
DEFLATE with the floating-point predictor, tiled; refuses anything else. Standard library and
numpy only; no file is executed or handed to a library that interprets it beyond zlib."""
import struct, zlib, math
import numpy as np

MAX_BYTES = 200_000_000

class Refused(ValueError):
    pass

def _tags(buf, off):
    n = struct.unpack_from("<H", buf, off)[0]
    if not 0 < n < 200:
        raise Refused(f"IFD of {n} entries")
    sizes = {1: 1, 2: 1, 3: 2, 4: 4, 5: 8, 11: 4, 12: 8, 16: 8}
    fmt = {1: "B", 2: "c", 3: "H", 4: "I", 5: "II", 11: "f", 12: "d", 16: "Q"}
    tags = {}
    for i in range(n):
        tag, typ, cnt, val = struct.unpack_from("<HHII", buf, off + 2 + 12 * i)
        if typ not in sizes or cnt > 10_000_000:
            raise Refused(f"tag {tag} type {typ} count {cnt}")
        size = sizes[typ] * cnt
        start = off + 2 + 12 * i + 8 if size <= 4 else val
        if start + size > len(buf):
            raise Refused(f"tag {tag} beyond the file")
        if typ == 2:
            tags[tag] = bytes(buf[start:start + cnt])
        elif typ == 5:
            tags[tag] = struct.unpack_from("<" + "I" * (2 * cnt), buf, start)
        else:
            tags[tag] = struct.unpack_from("<" + fmt[typ] * cnt, buf, start)
    nxt = struct.unpack_from("<I", buf, off + 2 + 12 * n)[0]
    return tags, nxt

def read(path):
    buf = open(path, "rb").read()
    if len(buf) > MAX_BYTES or buf[:4] != b"II*\x00":
        raise Refused("not a little-endian classic TIFF within bounds")
    tags, _ = _tags(buf, struct.unpack_from("<I", buf, 4)[0])
    W, H = tags[256][0], tags[257][0]
    want = {258: (32,), 259: (8,), 277: (1,), 317: (3,), 339: (3,)}
    for k, v in want.items():
        if tags.get(k) != v:
            raise Refused(f"tag {k} is {tags.get(k)}, not {v}")
    tw, th = tags[322][0], tags[323][0]
    offs, cnts = tags[324], tags[325]
    if H != 3600 or W not in (3600, 2400, 1800) or tw * th > 4_194_304:
        raise Refused(f"layout {W}x{H} tiles {tw}x{th}")
    scale, tie = tags[33550], tags[33922]
    geokeys = tags.get(34735, ())
    raster = None
    for i in range(4, len(geokeys), 4):
        if geokeys[i] == 1025:  # GTRasterTypeGeoKey
            raster = geokeys[i + 3]
    if raster != 2:
        raise Refused(f"raster type {raster}, not pixel-is-point")
    across, down = math.ceil(W / tw), math.ceil(H / th)
    if len(offs) != across * down:
        raise Refused("tile count")
    out = np.empty((down * th, across * tw), dtype=np.float32)
    for k, (o, c) in enumerate(zip(offs, cnts)):
        if o + c > len(buf):
            raise Refused("tile beyond the file")
        raw = zlib.decompressobj().decompress(buf[o:o + c], tw * th * 4 + 1)
        if len(raw) != tw * th * 4:
            raise Refused("tile's size")
        b = np.frombuffer(raw, dtype=np.uint8).reshape(th, tw * 4)
        b = np.cumsum(b, axis=1, dtype=np.uint8)  # the predictor's differencing undone, mod 256
        planes = b.reshape(th, 4, tw)  # most significant byte's plane first
        v = np.ascontiguousarray(planes.transpose(0, 2, 1)).view(">f4").reshape(th, tw)
        r, q = divmod(k, across)
        out[r * th:(r + 1) * th, q * tw:(q + 1) * tw] = v
    lon0, lat0 = tie[3], tie[4]
    return out[:H, :W].astype(np.float64), lat0, lon0, scale[0], scale[1]

class Mosaic:
    """1-second samples from several tiles: sample(lat_s, lon_s) by whole arc-seconds
    (pixel-is-point: a sample stands on whole seconds); the sea's missing tiles read 0."""
    def __init__(self, paths):
        self.t = {}
        for p in paths:
            a, lat0, lon0, dx, dy = read(p)
            if abs(dy - 1 / 3600) > 1e-12:
                raise Refused("not 1 arc-second north and south")
            self.t[(round(lat0 * 3600), round(lon0 * 3600))] = (a, round(dx * 3600 * 1000))
    def at(self, lat_s, lon_s):
        """lat_s, lon_s integer arrays of whole arc-seconds."""
        lat_s = np.asarray(lat_s); lon_s = np.asarray(lon_s)
        out = np.zeros(np.broadcast(lat_s, lon_s).shape)
        north = (np.floor((lat_s - 1) / 3600).astype(int) + 1) * 3600  # the tile whose NW corner row holds it
        # the tile covering [N-1, N) degrees has its first row at N: a sample at lat_s lies in the tile
        # with north edge ceil(lat_s/3600)*3600 unless it is exactly on a whole degree (then that tile's
        # first row, i.e. the tile to its south)
        north = np.where(lat_s % 3600 == 0, lat_s, (lat_s // 3600 + 1) * 3600)
        west = (lon_s // 3600) * 3600
        for (n, w), (a, dxm) in self.t.items():
            if dxm != 1000:
                raise Refused("a narrower tile: the reader is for 1 second east and west")
            sel = (north == n) & (west == w)
            if sel.any():
                out[sel] = a[(n - lat_s[sel]), (lon_s[sel] - w)]
        return out


class Bilinear:
    """The model's surface between its samples, across tiles of either width (1" or 1.5" east and
    west), the sea's missing tiles 0. lat_s and lon_s in arc-seconds (floats)."""
    def __init__(self, paths):
        self.t = {}
        for p in paths:
            a, lat0, lon0, dx, dy = read(p)
            self.t[(round(lat0), round(lon0))] = (a, dx * 3600.0)
    def _tile(self, n_deg, w_deg):
        return self.t.get((n_deg, w_deg))
    def at(self, lat_s, lon_s):
        lat_s = np.asarray(lat_s, float); lon_s = np.asarray(lon_s, float)
        out = np.zeros(np.broadcast(lat_s, lon_s).shape)
        lat_s, lon_s = np.broadcast_arrays(lat_s, lon_s)
        n = np.ceil(lat_s / 3600.0).astype(int)  # the tile's north edge in degrees
        w = np.floor(lon_s / 3600.0).astype(int)
        for (nd, wd), (a, step) in self.t.items():
            sel = (n == nd) & (w == wd)
            if not sel.any():
                continue
            r = (nd * 3600.0 - lat_s[sel])            # rows down from the north edge
            c = (lon_s[sel] - wd * 3600.0) / step     # columns east of the west edge
            H, W = a.shape
            r0 = np.clip(np.floor(r).astype(int), 0, H - 1); c0 = np.clip(np.floor(c).astype(int), 0, W - 1)
            r1 = np.clip(r0 + 1, 0, H - 1); c1 = np.clip(c0 + 1, 0, W - 1)  # the last row and column held at the edge
            fr = r - r0; fc = c - c0
            out[sel] = (a[r0, c0] * (1 - fr) * (1 - fc) + a[r0, c1] * (1 - fr) * fc
                        + a[r1, c0] * fr * (1 - fc) + a[r1, c1] * fr * fc)
        return out
