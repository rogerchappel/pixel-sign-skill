"""Classic: an icon and two words. The easiest to read from far away."""
from pixels import *

@scene("classic", "recording", 8, 150)
def recording(i):
    im, d = canvas()
    f = 0.35 + 0.65 * (0.5 + 0.5 * math.cos(i / 8 * 2 * math.pi))
    d.ellipse((0, 1, 13, 14), outline=RED)
    d.ellipse((3, 4, 10, 11), fill=shade(RED, f))
    lines(im, "ON AIR", "SHHH!", RED, WHITE)
    return im

@scene("classic", "meeting", 8, 250)
def meeting(i):
    im, d = canvas()
    d.rectangle((0, 1, 11, 8), fill=RED); d.rectangle((1, 9, 2, 10), fill=RED)   # big bubble
    for n in range(3):
        if (i % 4) > n:
            d.rectangle((2 + n * 3, 4, 3 + n * 3, 5), fill=WHITE)
    d.rectangle((6, 11, 13, 14), fill=ORANGE); im.putpixel((12, 15), ORANGE)       # reply
    lines(im, "IN A", "MEETING", WHITE, RED)
    return im

@scene("classic", "focus", 8, 200)
def focus(i):
    im, d = canvas()
    for n, r in enumerate((6, 4, 2)):
        on = (i // 2) % 4 in (n, 3)
        d.ellipse((7 - r, 8 - r, 6 + r, 7 + r), outline=ORANGE if on else shade(ORANGE, .3))
    d.rectangle((6, 7, 7, 8), fill=WHITE)
    lines(im, "FOCUS", "TIME", ORANGE, WHITE)
    return im

@scene("classic", "working", 10, 180)
def working(i):
    im, d = canvas()
    d.rectangle((1, 2, 12, 10), outline=BLUE)
    d.line((0, 12, 13, 12), fill=WHITE); d.line((0, 13, 13, 13), fill=DIM)
    n = min(i, 8)
    for k, (y, c, start, ln) in enumerate(((4, GREEN, 0, 4), (6, YELLOW, 2, 4), (8, PINK, 4, 4))):
        ln = max(0, min(ln * 2, (n - start) * 2))
        if ln:
            d.line((3, y, 2 + ln, y), fill=c)
    lines(im, "AT", "WORK", WHITE, BLUE)
    return im

HEART = ["..##...##..", ".####.####.", "###########", "###########", "###########",
         ".#########.", "..#######..", "...#####...", "....###....", ".....#....."]
SMALL = [".##.##.", "#######", "#######", ".#####.", "..###..", "...#..."]

@scene("classic", "mummy-only", 8, 150)
def mummy(i):
    im, d = canvas()
    if i in (0, 1, 3, 4):      # lub-dub
        bitmap(im, 1, 3, HEART, {"#": PINK})
        im.putpixel((4, 5), WHITE); im.putpixel((3, 6), WHITE)
    else:
        bitmap(im, 3, 5, SMALL, {"#": shade(PINK, .8)})
    lines(im, "MUMMY", "ONLY", PINK, WHITE)
    return im

@scene("classic", "almost-playtime", 12, 110)
def almost(i):
    im, d = canvas()
    t = i / 12
    y = round(8 * (1 - 4 * t * (1 - t)))          # bounce: 8 at floor, 0 at top
    squash = i == 0
    if squash:
        d.ellipse((2, 9, 11, 14), fill=YELLOW); d.line((2, 12, 11, 12), fill=RED)
    else:
        d.ellipse((3, y, 10, y + 7), fill=YELLOW)
        d.line((3, y + 3, 10, y + 3), fill=RED); d.line((4, y + 4, 9, y + 4), fill=BLUE)
    d.line((0, 15, 13, 15), fill=DIM)
    lines(im, "ALMOST", "PLAY!", WHITE, YELLOW)
    return im

@scene("classic", "playtime", 12, 130)
def play(i):
    im, d = canvas()
    d.ellipse((1, 2, 12, 13), fill=YELLOW)
    blink = i == 9
    for x in (4, 8):
        d.rectangle((x, 6 if blink else 5, x + 1, 6), fill=(60, 30, 0))
    d.line((4, 9, 9, 9), fill=(60, 30, 0)); d.line((5, 10, 8, 10), fill=RED)
    d.line((5, 11, 8, 11), fill=RED)
    rb = (RED, ORANGE, YELLOW, GREEN, BLUE, PINK)
    x = 15 + (37 - width("PLAY")) // 2
    for k, c in enumerate("PLAY"):
        x = text(im, x, 0, c, rb[(k - i // 2) % 6])
    text(im, 15 + (37 - width("TIME!")) // 2, 9, "TIME!", GREEN)
    return im

@scene("classic", "break", 12, 160)
def coffee(i):
    im, d = canvas()
    mugc = (70, 190, 255)
    d.rectangle((1, 6, 9, 14), fill=mugc); d.line((2, 6, 8, 6), fill=(120, 60, 20))
    d.line((10, 8, 12, 8), fill=mugc); d.line((12, 9, 12, 11), fill=mugc); d.line((10, 12, 12, 12), fill=mugc)
    for k, x in enumerate((3, 6)):
        for y in range(4):
            im.putpixel((x + ((i // 2 + y + k) % 4 < 2), 4 - y), (150, 150, 160))
    lines(im, "BREAK", "TIME", mugc, WHITE)
    return im

@scene("classic", "christmas", 8, 220)
def christmas(i):
    im, d = canvas()
    for top, half in ((2, 3), (5, 5), (8, 6)):
        for r in range(4):
            w = round(half * (r + 1) / 4); d.line((6 - w, top + r, 6 + w, top + r), fill=(20, 150, 50))
    d.rectangle((5, 12, 7, 14), fill=(120, 65, 20))
    d.line((5, 1, 7, 1), fill=YELLOW); d.line((6, 0, 6, 2), fill=YELLOW)
    for k, p in enumerate(((6, 4), (4, 7), (8, 6), (2, 11), (6, 10), (10, 11), (8, 9))):
        im.putpixel(p, (RED, YELLOW, BLUE, PINK)[(k + i // 2) % 4])
    lines(im, "MERRY", "XMAS!", GREEN, WHITE)
    return im

@scene("classic", "easter", 8, 180)
def easter(i):
    im, d = canvas()
    lean = (0, 1, 1, 0, 0, -1, -1, 0)[i]               # the egg rocks from its base
    for y, half in enumerate((1, 3, 4, 4, 5, 5, 6, 6, 6, 6, 5, 4, 2)):
        x = 7 + (lean if y < 6 else 0)
        c = YELLOW if y in (4, 5) else BLUE if y in (8, 9) else PINK
        d.line((x - half, y + 2, x + half - 1, y + 2), fill=c)
        if y == 8:
            for k in range(x - half, x + half, 3): im.putpixel((k, y + 2), WHITE)
    lines(im, "HAPPY", "EASTER", WHITE, YELLOW)
    return im

TURKEY = ["....o.r.o....", ".y..orrro..y.", ".yy.orrro.yy.", "..yyorrroyy..", "r..yohhhoy..r", "rr.ohhhhho.rr", ".rrohkhkhorr.", "..rrhhyhhrr..",
          "...bbhyhbb...", "..bbbbrbbbb..", "..bbbbrbbbb..", "..bbbbbbbbb..", "...bbbbbbb...", "....y...y....", "...yy...yy..."]
@scene("classic", "thanksgiving", 9, 200)
def thanksgiving(i):
    im, d = canvas()
    tail = (RED, ORANGE, YELLOW)                       # colours ripple through the tail
    bitmap(im, 0, 1, TURKEY, {"h": (225, 150, 90), "b": (130, 60, 20), "k": (0, 0, 0)} | {c: tail[(k + i // 3) % 3] for k, c in enumerate("ro")} | {"y": YELLOW})
    lines(im, "THANKS", "GIVING", ORANGE, WHITE)
    return im

@scene("classic", "halloween", 8, 140)
def halloween(i):
    im, d = canvas()
    glow = shade((255, 240, 90), (.9, .7, 1, .6, .8, 1, .65, .75)[i])
    d.ellipse((0, 3, 13, 15), fill=(200, 65, 0))
    d.rectangle((6, 0, 7, 3), fill=(40, 150, 50))
    bitmap(im, 2, 6, ["..#....#..", ".###..###.", "..........", "#........#", "##.#..#.##", ".########.", "..##..##.."], {"#": glow})
    lines(im, "HALLO", "WEEN!", ORANGE, (190, 110, 255))
    return im
