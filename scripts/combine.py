"""Join signs into one that alternates between them. Needs Pillow."""
from PIL import Image, ImageSequence
from gif import save

MAX_FRAMES = 50        # the clock's limit for one GIF
STAGE_MS = 3200        # long enough to read each part

def combine(paths, out):
    room = MAX_FRAMES // len(paths)
    frames, times = [], []
    for p in paths:
        with Image.open(p) as im:
            part = [(f.convert("RGB"), f.info.get("duration") or 100) for f in ImageSequence.Iterator(im)]
        stage = []
        while len(stage) < room and sum(t for _, t in stage) < STAGE_MS:
            stage += part
        stage = stage[:room]
        short = STAGE_MS - sum(t for _, t in stage)
        if short > 0:                                # out of frames: hold the last one
            stage[-1] = (stage[-1][0], stage[-1][1] + min(short, 1200))
        frames += [f for f, _ in stage]; times += [t for _, t in stage]
    save(frames, out, times)
    return out
