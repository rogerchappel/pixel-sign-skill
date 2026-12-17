"""Write GIFs the TC002 plays cleanly.

Most encoders, Pillow included, save only the pixels that changed and mark the rest
see-through. Browsers fill those in, but the clock shows some of them as blank. So here
every frame is complete, with one shared palette and no transparency.
"""
import struct

def _lzw(pixels, bits):
    clear, end = 1 << bits, (1 << bits) + 1
    out, acc, used = bytearray(), 0, 0
    table, size = {(p,): p for p in range(clear)}, bits + 1
    def put(code):
        nonlocal acc, used
        acc |= code << used; used += size
        while used >= 8:
            out.append(acc & 255); acc >>= 8; used -= 8
    put(clear)
    nxt, cur = end + 1, ()
    for p in pixels:
        if cur + (p,) in table:
            cur += (p,); continue
        put(table[cur])
        if nxt < 4096:
            table[cur + (p,)] = nxt
            if nxt == 1 << size: size += 1
            nxt += 1
        else:
            put(clear)
            table, size, nxt = {(q,): q for q in range(clear)}, bits + 1, end + 1
        cur = (p,)
    put(table[cur]); put(end)
    if used: out.append(acc & 255)
    return bytes(out)

def save(frames, path, ms):
    """frames: Pillow images, all one size. ms: one duration or a list."""
    times = ms if isinstance(ms, list) else [ms] * len(frames)
    frames = [f.convert("RGB") for f in frames]
    w, h = frames[0].size
    data = [[tuple(b[k:k + 3]) for k in range(0, len(b), 3)] for b in (f.tobytes() for f in frames)]
    palette = {c: k for k, c in enumerate(sorted({c for f in data for c in f}))}
    if len(palette) > 256:
        raise ValueError(f"{path}: {len(palette)} colours, but a GIF holds 256")
    bits = max(2, (len(palette) - 1).bit_length())
    out = bytearray(b"GIF89a" + struct.pack("<HHBBB", w, h, 0xF0 | (bits - 1), 0, 0))
    out += b"".join(bytes(c) for c in palette).ljust(3 << bits, b"\0")
    out += b"!\xff\x0bNETSCAPE2.0\x03\x01\0\0\0"
    for f, t in zip(data, times):
        out += b"!\xf9\x04\x04" + struct.pack("<H", round(t / 10)) + b"\0\0"
        out += b"," + struct.pack("<HHHHB", 0, 0, w, h, 0) + bytes([bits])
        z = _lzw([palette[c] for c in f], bits)
        for k in range(0, len(z), 255):
            out += bytes([len(z[k:k + 255])]) + z[k:k + 255]
        out += b"\0"
    with open(path, "wb") as fh:
        fh.write(out + b";")
