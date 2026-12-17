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
    "christmas": ("SANTA EXPRESS", "MERRY XMAS", GREEN),
    "easter": ("BUNNY HOPPER", "HAPPY EASTER", YELLOW),
    "thanksgiving": ("GRAVY TRAIN", "GIVE THANKS", ORANGE),
    "halloween": ("GHOST TRAIN", "HALLOWEEN", (190, 110, 255)),
}
FLIPS = 18

def board(i, rows, seed):
    """Frame i of the flaps rattling round to rows of (text, colour). Settled by FLIPS."""
    im, d = canvas()
    rnd = random.Random(f"{seed}{i}")
    for r, (s, c) in enumerate(rows):
        y = r * 9
        for k, ch in enumerate(s.center(13)):
            x = k * 4
            d.rectangle((x, y, x + 2, y + 6), fill=FLAP)
            if i >= 4 + k * .8 + r * 3:
                tiny(im, x, y + 1, ch, c)
            elif (i + k) % 3 == 0:      # flap caught mid-turn
                d.rectangle((x, y + 3, x + 2, y + 3), fill=shade(TOP, .6))
            else:
                tiny(im, x, y + 1, rnd.choice("ABCDEFGHKLMNPRSTUVWXYZ0123456789"), shade(TOP, .5))
    return im

def make(name, top, status, colour):
    blink = [1100, 350] * 3
    @scene("station", name, FLIPS + len(blink), [70] * FLIPS + blink)
    def draw(i):
        dim = i >= FLIPS and (i - FLIPS) % 2
        return board(i, ((top, TOP), (status, shade(colour, .45) if dim else colour)), name)

for n, row in BOARD.items():
    make(n, *row)
