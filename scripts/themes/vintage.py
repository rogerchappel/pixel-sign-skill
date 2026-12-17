"""Vintage: warm-lit objects from an old studio."""
from pixels import *

AMBER, CREAM, BRASS, BROWN = (255, 140, 20), (255, 215, 150), (190, 115, 25), (80, 38, 8)

def reel(d, im, cx, cy, r, turn, color):
    d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=color, fill=(125, 62, 14))
    for k in range(3):                       # three holes going round
        a = turn + k * 2 * math.pi / 3
        x, y = cx + round(r * .55 * math.cos(a)), cy + round(r * .55 * math.sin(a))
        d.rectangle((x - 1, y - 1, x, y), fill=(0, 0, 0))
    im.putpixel((cx, cy), CREAM)

@scene("vintage", "recording", 12, 110)
def recording(i):
    """Tape reel turning beside a lit studio lightbox."""
    im, d = canvas()
    reel(d, im, 7, 7, 7, i / 12 * 2 * math.pi / 3, AMBER)
    d.line((14, 8, 14, 15), fill=BRASS)
    glow = .75 + .25 * math.cos(i / 12 * 2 * math.pi)
    d.rectangle((17, 1, 51, 14), fill=shade((150, 8, 0), glow), outline=shade(RED, glow))
    text(im, 21, 4, "ON AIR", mix(AMBER, (255, 240, 200), glow))
    return im

PHONE = [".##########.", "############", "###.####.###", "##..####..##", "...######...", "..########..",
         ".###....###.", ".##.#..#.##.", ".##......##.", ".##.#..#.##.", "############", "############"]
@scene("vintage", "meeting", 16, 90)
def meeting(i):
    """Old telephone ringing off the hook."""
    im, d = canvas()
    ring = i < 8
    dx = (i % 2) if ring else 0
    bitmap(im, 2, 6, PHONE[4:], {"#": (200, 30, 10), ".": (0, 0, 0)})
    d.rectangle((5, 8, 10, 11), fill=CREAM); d.rectangle((7, 9, 8, 10), fill=(200, 30, 10))
    bitmap(im, 2 + dx, 2 if ring else 3, PHONE[:4], {"#": RED})
    if ring and i % 4 < 2:
        for x in (0, 15): d.line((x, 7, x, 10), fill=AMBER)
    text(im, 25, 0, "ON A", AMBER); text(im, 25, 9, "CALL", CREAM)
    return im

@scene("vintage", "focus", 16, 130)
def focus(i):
    """Desk lamp in a dark room, with a moth."""
    im, d = canvas()
    for y in range(6, 15):                   # pool of light
        w = (y - 5)
        d.line((11 - w // 2, y, 13 + w, y), fill=mix((95, 60, 12), (45, 24, 2), (y - 6) / 9))
    d.line((2, 14, 2, 7), fill=BRASS); d.line((2, 7, 6, 2), fill=BRASS)
    d.polygon([(7, 1), (11, 1), (14, 5), (6, 5)], fill=(30, 130, 70)); d.line((8, 6, 12, 6), fill=(255, 245, 200))
    d.line((0, 15, 23, 15), fill=BROWN)
    a = i / 16 * 2 * math.pi
    mx, my = 16 + round(2 * math.cos(a)), 8 + round(3 * math.sin(2 * a))
    im.putpixel((mx, my), CREAM)
    if i % 2: im.putpixel((mx + 1, my - 1), CREAM)
    text(im, 27, 0, "DEEP", shade(CREAM, .75)); text(im, 25, 9, "FOCUS", AMBER)
    return im

@scene("vintage", "working", 22, [150] * 14 + [350] * 8)
def working(i):
    """Typewriter tapping out the word."""
    im, d = canvas()
    word = "WORKING"
    n = min(i // 2 + 1, 7)
    d.rectangle((3, 0, 48, 9), fill=(60, 34, 8))
    x = text(im, 8, 1, word[:n], (255, 235, 190))
    if n == 7 and i % 2 == 0: d.rectangle((x, 1, x, 7), fill=(200, 30, 10))
    d.rectangle((0, 10, 51, 10), fill=BRASS); d.rectangle((0, 8, 1, 11), fill=BRASS); d.rectangle((50, 8, 51, 11), fill=BRASS)
    d.rectangle((4, 11, 47, 15), fill=(20, 60, 55))
    hit = (i * 7) % 10 if i < 14 and i % 2 == 0 else -1
    for k in range(10):
        for r in (0, 1):
            d.point((7 + k * 4 + r * 2, 12 + r * 2), fill=AMBER if hit == k and r == k % 2 else CREAM)
    return im

@scene("vintage", "mummy-only", 24, 120)
def mummy(i):
    """Motel neon with chasing bulbs and one dodgy tube."""
    im, d = canvas()
    edge = [(x, 0) for x in range(52)] + [(51, y) for y in range(1, 16)] + [(x, 15) for x in range(50, -1, -1)] + [(0, y) for y in range(14, 0, -1)]
    for k, p in enumerate(edge):
        if k % 2 == 0:
            im.putpixel(p, (255, 190, 70) if (k // 2 - i) % 4 == 0 else (80, 42, 4))
    beat = i % 12 in (0, 1, 3, 4)
    outline = [".##.##.", "#..#..#", "#.....#", "#.....#", ".#...#.", "..#.#..", "...#..."]
    bitmap(im, 5, 4, outline, {"#": (255, 60, 90) if beat else (150, 20, 45)})
    text(im, 17, 1, "MUMMY", PINK)
    tiny(im, 23, 9, "ONLY", shade(CREAM, .3) if i in (15, 17, 18) else (90, 220, 255))
    return im

@scene("vintage", "almost-playtime", 12, 160)
def almost(i):
    """Boiler gauge with the needle trembling into the green."""
    im, d = canvas()
    cx, cy = 9, 13
    for k in range(0, 181, 5):
        a = math.radians(180 - k)
        c = RED if k < 70 else AMBER if k < 125 else GREEN
        for r in (9, 8): im.putpixel((cx + round(r * math.cos(a)), min(15, max(0, cy - round(r * math.sin(a))))), c)
    a = math.radians(180 - (118, 122, 120, 126, 124, 130, 126, 134, 128, 130, 122, 124)[i])
    d.line((cx, cy, cx + round(7 * math.cos(a)), cy - round(7 * math.sin(a))), fill=CREAM)
    d.rectangle((cx - 1, cy - 1, cx + 1, cy + 1), fill=BRASS); d.line((0, 15, 18, 15), fill=BRASS)
    text(im, 21, 0, "ALMOST", AMBER); text(im, 24, 9, "THERE", CREAM)
    return im

@scene("vintage", "playtime", 16, 110)
def play(i):
    """Record player with notes floating off it."""
    im, d = canvas()
    d.ellipse((0, 1, 14, 15), fill=(45, 20, 60), outline=(120, 70, 150))
    d.ellipse((4, 5, 10, 11), fill=RED); im.putpixel((7, 8), CREAM)
    for k in (0, math.pi):                  # light sliding round the grooves
        a = i / 16 * 2 * math.pi + k
        for r in (5, 6): im.putpixel((7 + round(r * math.cos(a)), 8 + round(r * math.sin(a))), (200, 160, 220))
    d.line((16, 1, 16, 7), fill=BRASS); d.line((16, 7, 12, 10), fill=BRASS); d.rectangle((15, 0, 17, 1), fill=CREAM)
    for k, c in enumerate((GREEN, YELLOW)):
        t = (i + k * 8) % 16; y = 13 - t
        x = (46, 20)[k] + (1 if t % 8 < 4 else 0)
        bitmap(im, x, y, [".##", ".#.", ".#.", "##.", "##."], {"#": c})
    text(im, 26, 0, "LETS", CREAM); text(im, 25, 9, "PLAY", GREEN)
    return im

@scene("vintage", "break", 16, 140)
def coffee(i):
    """Diner cup on a saucer, steam curling up."""
    im, d = canvas()
    d.rectangle((2, 7, 11, 11), fill=CREAM); d.line((3, 12, 10, 12), fill=CREAM); d.line((4, 13, 9, 13), fill=CREAM)
    d.line((3, 7, 10, 7), fill=(110, 50, 10)); d.line((2, 9, 11, 9), fill=(200, 30, 10))     # coffee, red stripe
    d.line((12, 8, 13, 8), fill=CREAM); d.line((14, 9, 14, 10), fill=CREAM); d.line((12, 11, 13, 11), fill=CREAM)
    d.line((0, 14, 13, 14), fill=BRASS); d.line((2, 15, 11, 15), fill=BROWN)
    for k, x in enumerate((4, 8)):
        for y in range(6):
            wave = round(math.sin(i / 16 * 2 * math.pi + y * 1.1 + k * 2))
            im.putpixel((x + wave, 5 - y), shade((170, 150, 130), 1 - y * .15))
    text(im, 20, 0, "COFFEE", AMBER); text(im, 23, 9, "BREAK", CREAM)
    return im

@scene("vintage", "christmas", 12, 200)
def christmas(i):
    """A string of big old glass bulbs, taking turns."""
    im, d = canvas()
    for x in range(W): im.putpixel((x, round(1 - math.cos(x / 13 * 2 * math.pi))), (30, 80, 35))
    for k in range(8):
        x = 1 + k * 7
        y = round(1 - math.cos((x + .5) / 13 * 2 * math.pi)) + 1
        c = ((255, 60, 30), AMBER, (60, 190, 80), (70, 130, 255))[k % 4]
        c = c if (k + i // 3) % 4 else shade(c, .3)
        d.point((x, y), fill=BRASS); d.rectangle((x - 1, y + 1, x + 1, y + 2), fill=c); d.point((x, y + 3), fill=c)
    text(im, 0, 9, "MERRY XMAS", CREAM)
    return im

HARE = ["..##..##..", "..##..##..", "..#p..#p..", "..#p..#p..", "..######..", ".########.", ".#k####k#.", ".###pp###.", "..######.."]
@scene("vintage", "easter", 12, 130)
def easter(i):
    """Tin rabbit bobbing on its spring in a painted egg."""
    im, d = canvas()
    y = (4, 2, 1, 0, 0, 0, 0, 1, 2, 4, 5, 5)[i]
    bitmap(im, 2, y, HARE, {"#": CREAM, "p": (255, 110, 120), "k": BROWN})
    for k in range(y + 9, 12): d.line((5 + k % 2, k, 7 + k % 2, k), fill=BRASS)
    for k in range(12): im.putpixel((1 + k, 10 + k % 2), (60, 150, 170))      # cracked shell
    d.rectangle((1, 12, 12, 13), fill=(60, 150, 170)); d.line((1, 12, 12, 12), fill=AMBER)
    d.line((2, 14, 11, 14), fill=(60, 150, 170)); d.line((4, 15, 9, 15), fill=(60, 150, 170))
    lines(im, "HAPPY", "EASTER", AMBER, CREAM)
    return im

@scene("vintage", "thanksgiving", 16, 140)
def thanksgiving(i):
    """Pie cooling on the windowsill."""
    im, d = canvas()
    d.polygon([(1, 8), (4, 6), (11, 6), (14, 8)], fill=(215, 130, 45))
    for x in (4, 7, 10): d.line((x, 7, x + 1, 7), fill=(120, 45, 10))       # slits in the crust
    for x in range(0, 16): im.putpixel((x, 8 + x % 2), CREAM)
    d.polygon([(1, 10), (14, 10), (12, 13), (3, 13)], fill=(150, 160, 170))
    d.line((0, 14, 16, 14), fill=BRASS); d.line((0, 15, 16, 15), fill=BROWN)
    for k, x in enumerate((4, 10)):
        for y in range(5):
            wave = round(math.sin(i / 16 * 2 * math.pi + y * 1.1 + k * 2))
            im.putpixel((x + wave, 4 - y), shade((170, 150, 130), 1 - y * .17))
    text(im, 24, 0, "GIVE", AMBER); text(im, 20, 9, "THANKS", CREAM)
    return im

BAT = [["#.....#", "##.#.##", ".#####.", "...#..."], ["...#...", ".#####.", "##.#.##", "#.....#"]]
@scene("vintage", "halloween", 16, 130)
def halloween(i):
    """A bat crossing the full moon."""
    im, d = canvas()
    d.ellipse((0, 1, 12, 13), fill=(235, 190, 100))
    for box in ((3, 4, 4, 5), (8, 3, 9, 3), (7, 9, 9, 10)): d.rectangle(box, fill=(200, 150, 70))
    bitmap(im, i * 22 // 16 - 8, 5 + (i // 2 % 2), BAT[i // 2 % 2], {"#": (45, 10, 60)})
    d.line((0, 15, 12, 15), fill=BROWN)
    for x in (2, 6, 10): d.line((x, 13, x, 15), fill=BROWN)                 # fence
    lines(im, "TRICK OR", "TREAT", AMBER, CREAM)
    return im
