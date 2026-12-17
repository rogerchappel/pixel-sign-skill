"""Draw someone's own words as an animated sign in the look of a theme. Needs Pillow."""
import math
from gif import save
from pixels import *
from themes import arcade, station, vintage

PAGES, PAGE_MS = 5, 3000       # a page is two lines; more than 5 leaves too few of the clock's 50 frames for each

# Each style draws frame i of n for a page of one or two lines.
def speech(i, n, rows):
    """Arcade: the robot says it, a letter at a time."""
    im, d = canvas()
    total = sum(map(len, rows))
    left = math.ceil(total * min(1, 2 * (i + 1) / n))
    bitmap(im, 0, 8 - (left < total and i % 2), arcade.BOT[0], arcade.PAL)
    for s, y, c in zip(rows, (2, 10) if len(rows) == 2 else (6,), (YELLOW, WHITE)):
        tiny(im, 12, y, s[:left], c); left = max(0, left - len(s))
    return im

def flaps(i, n, rows):
    """Station: the board rattles round to it."""
    return station.board(int(i * 2 * station.FLIPS / n), list(zip([*rows, ""], (station.TOP, YELLOW))), rows[0])

def bulbs(i, n, rows):
    """Vintage: theatre sign with chasing bulbs."""
    im, d = canvas()
    edge = [(x, 0) for x in range(51)] + [(51, y) for y in range(15)] + [(x, 15) for x in range(51, 0, -1)] + [(0, y) for y in range(15, 0, -1)]
    for k, p in enumerate(edge[::2]):
        im.putpixel(p, (255, 190, 70) if (k - i) % 4 == 0 else (80, 42, 4))
    for s, y, c in zip(rows, (2, 9) if len(rows) == 2 else (5,), (vintage.AMBER, vintage.CREAM)):
        tiny(im, (W + 1 - len(s) * 4) // 2, y, s, c)
    return im

def plain(i, n, rows):
    """Classic, and any theme without its own style: big letters, gently pulsing."""
    im, d = canvas()
    glow = shade(YELLOW, .75 + .25 * math.cos(i / n * 2 * math.pi))
    for s, y, c in zip(rows, (0, 9) if len(rows) == 2 else (4,), (WHITE, glow) if len(rows) == 2 else (glow,)):
        text(im, (W - width(s)) // 2, y, s, c)
    return im

# theme: (style, pixels available for a line, how to measure one)
def narrow(s): return len(s) * 4 - 1
STYLES = {"arcade": (speech, 40, narrow), "station": (flaps, 52, narrow), "vintage": (bulbs, 48, narrow)}

def message(words, theme, path):
    """Save words as a GIF at path. Raises ValueError with a reason to show the user if they won't fit."""
    draw, room, size = STYLES.get(theme, (plain, W, width))
    words = words.upper().replace("’", "'").split()
    bad = sorted({c for w in words for c in w if c not in G})
    if not words: raise ValueError("the message is empty")
    if bad: raise ValueError(f"can't draw {' '.join(bad)} (only letters, numbers and ! ? . , : ' - &)")
    rows = []
    for w in words:
        if size(w) > room: raise ValueError(f"'{w}' is too long for one line in {theme}. Shorten it or try --theme station, which fits 13 letters")
        if rows and size(f"{rows[-1]} {w}") <= room: rows[-1] += " " + w
        else: rows.append(w)
    pages = [rows[k:k + 2] for k in range(0, len(rows), 2)]
    if len(pages) > PAGES: raise ValueError(f"that needs {len(pages)} screens and {PAGES} is the most. Shorten it")
    n = min(16, 50 // len(pages) // 4 * 4)           # a multiple of 4 keeps the bulbs chasing smoothly
    save([draw(i, n, p) for p in pages for i in range(n)], path, PAGE_MS // n)
