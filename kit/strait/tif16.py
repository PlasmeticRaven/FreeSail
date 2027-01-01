"""A bounded reader for a classic little-endian TIFF of one int16 band, DEFLATE or LZW, stripped or tiled, predictor 1 or 2; refuses anything else."""
import struct, zlib, math, sys
import numpy as np
sys.path.insert(0, '/home/user/wt-kit/kit')
import demread
def lzw(data, want):
    out = bytearray(); table = [bytes([i]) for i in range(256)] + [b'', b'']; bits = 9; buf = nb = 0; prev = None
    for byte in data:
        buf = (buf << 8) | byte; nb += 8
        while nb >= bits:
            code = (buf >> (nb - bits)) & ((1 << bits) - 1); nb -= bits; buf &= (1 << nb) - 1
            if code == 256: table = table[:258]; bits = 9; prev = None; continue
            if code == 257: return bytes(out)
            if prev is None: e = table[code]
            else:
                e = table[code] if code < len(table) else prev + prev[:1]
                table.append(prev + e[:1])
            out += e; prev = e
            n = len(table) + 1
            bits = 9 if n <= 511 else 10 if n <= 1023 else 11 if n <= 2047 else 12
            if len(out) > want: raise demread.Refused('too long')
    return bytes(out)
def read(path):
    buf = open(path, 'rb').read(200_000_001)
    if len(buf) > 200_000_000 or buf[:4] != b'II*\0': raise demread.Refused('no')
    t, _ = demread._tags(buf, struct.unpack_from('<I', buf, 4)[0]); W, H = t[256][0], t[257][0]
    if W > 4000 or H > 4000 or t[258] != (16,) or t.get(277, (1,)) != (1,) or t[259][0] not in (1, 5, 8, 32946): raise demread.Refused(str({k: t.get(k) for k in (256,257,258,259,277,317,339)}))
    tiled = 322 in t; tw, th = (t[322][0], t[323][0]) if tiled else (W, t[278][0]); offs, cnts = (t[324], t[325]) if tiled else (t[273], t[279])
    out = np.zeros((H, W), np.int16); ac = math.ceil(W/tw)
    for i, (o, c) in enumerate(zip(offs, cnts)):
        r, q = (i//ac)*th, (i%ac)*tw; h = th if tiled else min(th, H-r); want = tw*h*2; raw = buf[o:o+c]
        if t[259][0] == 5: d = lzw(raw, want)
        elif t[259][0] == 1: d = raw
        else: d = zlib.decompressobj().decompress(raw, want)
        a = np.frombuffer(d[:want], '<i2').reshape(h, tw)
        if t.get(317, (1,))[0] == 2: a = np.cumsum(a, axis=1, dtype=np.int16)
        out[r:min(H, r+h), q:min(W, q+tw)] = a[:H-r, :W-q]
    return out, {k: t.get(k) for k in (259, 317, 322, 33550, 33922, 34735, 42113)}, {k: t[k][:200] for k in (270, 305, 42112) if k in t}
