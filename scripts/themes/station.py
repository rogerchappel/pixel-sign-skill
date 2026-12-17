"""Station: a railway split-flap board that rattles round to the next announcement."""
import random
from pixels import *

FLAP, TOP = (26, 17, 5), (255, 205, 120)
BOARD = {  # what's running, its status, status colour
    "recording": ("RECORDING", "DO NOT BOARD", RED),
    "meeting": ("MEETING", "DELAYED", RED),
    "focus": ("FOCUS", "QUIET COACH", ORANGE),
    "working": ("WORK EXPRESS", "ON TIME", BLUE),
    "mummy-only": ("MUMMY ONLY", "NOW BOARDING", PINK),
    "break": ("COFFEE STOP", "BACK SOON", (90, 220, 255)),
    "almost-playtime": ("PLAYTIME", "ARRIVING", YELLOW),
    "playtime": ("PLAYTIME", "ALL ABOARD!", GREEN),
}
FLIPS = 18

def make(name, top, status, colour):
    rows = [(s.center(13), c) for s, c in ((top, TOP), (status, colour))]
    blink = [1100, 350] * 3
    @scene("station", name, FLIPS + len(blink), [70] * FLIPS + blink)
    def draw(i):
        im, d = canvas()
        rnd = random.Random(f"{name}{i}")
        for r, (s, c) in enumerate(rows):
            y = r * 9
            for k, ch in enumerate(s):
                x = k * 4
                d.rectangle((x, y, x + 2, y + 6), fill=FLAP)
                settled = i >= 4 + k * .8 + r * 3
                if settled:
                    tiny(im, x, y + 1, ch, shade(c, .45) if r and i >= FLIPS and (i - FLIPS) % 2 else c)
                elif (i + k) % 3 == 0:      # flap caught mid-turn
                    d.rectangle((x, y + 3, x + 2, y + 3), fill=shade(TOP, .6))
                else:
                    tiny(im, x, y + 1, rnd.choice("ABCDEFGHKLMNPRSTUVWXYZ0123456789"), shade(TOP, .5))
        return im

for n, row in BOARD.items():
    make(n, *row)
