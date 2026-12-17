"""Shared drawing helpers: palette, two pixel fonts, sprites and scene registration."""
import math
from PIL import Image, ImageDraw

W, H = 52, 16
# Colour carries the message from across the room: red = stay out, orange/blue = quiet,
# pink = one person only, yellow = nearly, green = come in.
RED, ORANGE, BLUE, PINK = (255, 30, 30), (255, 130, 0), (60, 150, 255), (255, 70, 160)
YELLOW, GREEN, WHITE, DIM = (255, 210, 0), (40, 230, 80), (255, 255, 255), (70, 70, 80)

G = {  # 7-row proportional font, capitals only
"A":".##. #..# #..# #### #..# #..# #..#","B":"###. #..# #..# ###. #..# #..# ###.",
"C":".### #... #... #... #... #... .###","D":"###. #..# #..# #..# #..# #..# ###.",
"E":"#### #... #... ###. #... #... ####","F":"#### #... #... ###. #... #... #...",
"G":".### #... #... #.## #..# #..# .###","H":"#..# #..# #..# #### #..# #..# #..#",
"I":"### .#. .#. .#. .#. .#. ###","J":"..## ...# ...# ...# ...# #..# .##.",
"K":"#..# #..# #.#. ##.. #.#. #..# #..#","L":"#... #... #... #... #... #... ####",
"M":"#...# ##.## #.#.# #.#.# #...# #...# #...#","N":"#...# ##..# #.#.# #..## #...# #...# #...#",
"O":".##. #..# #..# #..# #..# #..# .##.","P":"###. #..# #..# ###. #... #... #...",
"Q":".##. #..# #..# #..# #..# #.#. .#.#","R":"###. #..# #..# ###. #.#. #..# #..#",
"S":".### #... #... .##. ...# ...# ###.","T":"##### ..#.. ..#.. ..#.. ..#.. ..#.. ..#..",
"U":"#..# #..# #..# #..# #..# #..# .##.","V":"#...# #...# #...# #...# #...# .#.#. ..#..",
"W":"#...# #...# #...# #.#.# #.#.# ##.## #...#","X":"#...# #...# .#.#. ..#.. .#.#. #...# #...#",
"Y":"#...# #...# .#.#. ..#.. ..#.. ..#.. ..#..","Z":"#### ...# ..#. .#.. #... #... ####",
"0":".##. #..# #..# #..# #..# #..# .##.","1":".#. ##. .#. .#. .#. .#. ###",
"2":".##. #..# ...# ..#. .#.. #... ####","3":"###. ...# ...# .##. ...# ...# ###.",
"4":"#..# #..# #..# #### ...# ...# ...#","5":"#### #... ###. ...# ...# #..# .##.",
"6":".##. #... #... ###. #..# #..# .##.","7":"#### ...# ...# ..#. .#.. .#.. .#..",
"8":".##. #..# #..# .##. #..# #..# .##.","9":".##. #..# #..# .### ...# ...# .##.",
"!":"# # # # # . #","?":"##. ..# ..# .#. .#. ... .#.",":":". # . . . # .",".":". . . . . . #",
"'":"# # . . . . .","-":"... ... ... ### ... ... ..."," ":".. .. .. .. .. .. ..",
}

def width(s):
    return sum(len(G[c].split()[0]) + 1 for c in s) - 1

def text(im, x, y, s, color):
    """Draw s with its top-left at x,y. Returns the x after the text."""
    for c in s.upper():
        rows = G[c].split()
        for r, row in enumerate(rows):
            for k, p in enumerate(row):
                if p == "#" and 0 <= x + k < W and 0 <= y + r < H:
                    im.putpixel((x + k, y + r), color)
        x += len(rows[0]) + 1
    return x

def lines(im, top, bottom, c1, c2=None, left=15):
    """Two centred lines of text to the right of a 14px icon (37px of room)."""
    for s, y, c in ((top, 0, c1), (bottom, 9, c2 or c1)):
        w = width(s)
        assert w <= W - left, f"'{s}' is {w}px wide, only {W-left} available"
        text(im, left + (W - left - w) // 2, y, s, c)

def bitmap(im, x, y, rows, palette):
    for r, row in enumerate(rows):
        for k, p in enumerate(row):
            if p in palette and 0 <= x + k < W and 0 <= y + r < H:
                im.putpixel((x + k, y + r), palette[p])

def shade(c, f):
    return tuple(int(v * f) for v in c)


T = dict(zip("ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789!?:.'- ", (r.split("/") for r in """
.#./#.#/###/#.#/#.# ##./#.#/##./#.#/##. .##/#../#../#../.## ##./#.#/#.#/#.#/##. ###/#../##./#../### ###/#../##./#../#..
.##/#../#.#/#.#/.## #.#/#.#/###/#.#/#.# ###/.#./.#./.#./### ..#/..#/..#/#.#/.#. #.#/#.#/##./#.#/#.# #../#../#../#../###
#.#/###/###/#.#/#.# ##./#.#/#.#/#.#/#.# .#./#.#/#.#/#.#/.#. ##./#.#/##./#../#.. .#./#.#/#.#/.#./..# ##./#.#/##./#.#/#.#
.##/#../.#./..#/##. ###/.#./.#./.#./.#. #.#/#.#/#.#/#.#/### #.#/#.#/#.#/#.#/.#. #.#/#.#/###/###/#.# #.#/#.#/.#./#.#/#.#
#.#/#.#/.#./.#./.#. ###/..#/.#./#../### ###/#.#/#.#/#.#/### .#./##./.#./.#./### ##./..#/.#./#../### ##./..#/.#./..#/##.
#.#/#.#/###/..#/..# ###/#../##./..#/##. .##/#../###/#.#/### ###/..#/.#./.#./.#. ###/#.#/###/#.#/### ###/#.#/###/..#/##.
.#./.#./.#./.../.#. ##./..#/.#./.../.#. .../.#./.../.#./... .../.../.../.../.#. .#./.#./.../.../... .../.../###/.../...
.../.../.../.../...""".split())))

T["+"] = ["...", '.#.', '###', '.#.', "..."]
T["O"] = ['###', '#.#', '#.#', '#.#', '###']
T["Q"] = ['###', '#.#', '#.#', '###', '..#']

def tiny(im, x, y, s, color):
    """3x5 capitals, 4px per character, so 13 fit across the clock."""
    for c in s.upper():
        bitmap(im, x, y, T[c], {"#": color})
        x += 4
    return x

def mix(a, b, f):
    return tuple(int(p + (q - p) * f) for p, q in zip(a, b))

SCENES = {}
def scene(theme, name, frames, ms):
    """Register f(i) -> image. ms is one duration, or a list with one per frame."""
    def deco(f):
        SCENES.setdefault(theme, {})[name] = (f, frames, ms if isinstance(ms, list) else [ms] * frames)
        return f
    return deco

def canvas(bg=(0, 0, 0)):
    im = Image.new("RGB", (W, H), bg)
    return im, ImageDraw.Draw(im)
