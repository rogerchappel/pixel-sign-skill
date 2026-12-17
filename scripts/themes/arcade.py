"""Arcade: scenes from a game that doesn't exist, starring a small robot."""
from pixels import *

CYAN, PURPLE, GRASS, SKY = (40, 220, 255), (150, 60, 255), (30, 150, 50), (0, 0, 0)
PAL = {"c": CYAN, "w": WHITE, "k": (10, 20, 40), "r": RED, "o": ORANGE, "y": YELLOW, "g": GREEN, "p": PURPLE, "d": (80, 30, 140), "b": (110, 60, 20)}
BOT = [["...y....", "...c....", ".cccccc.", ".ckwckw.", ".cccccc.", "..oooo..", "..c..c..", ".cc..cc."],
       ["...y....", "...c....", ".cccccc.", ".ckwckw.", ".cccccc.", "..oooo..", "...cc...", "..cc.c.."]]
BEAST = [".....y.....y..", "....yy....yy..", "...pppppppppp.", "..pppppppppppp", "..ppkkppppkkpp", ".dpppppppppppp",
         "dpppppwwwwpppp", "dppppppppppppp", "dppppppppppppp", "ddpppppppppppd", ".dd.dd..dd.dd."]

@scene("arcade", "recording", 16, 150)
def recording(i):
    """Don't wake the beast."""
    im, d = canvas()
    b = 1 if i % 16 < 8 else 0
    bitmap(im, 0, 4 + b, BEAST, PAL)
    d.line((0, 15, 14, 15), fill=GRASS)
    t = i % 16                               # one Z drifting off
    if t < 13:
        bitmap(im, 14 + t // 5, 7 - t // 2, ["###", ".#.", "###"], {"#": shade(CYAN, 1 - t / 18)})
    text(im, 23, 0, "SHHH!", RED); tiny(im, 16, 10, "RECORDING", WHITE)
    return im

@scene("arcade", "meeting", 20, 160)
def meeting(i):
    """Dialogue box with a character who won't stop talking."""
    im, d = canvas()
    d.rectangle((0, 1, 11, 14), outline=ORANGE, fill=(50, 20, 0))
    d.rectangle((3, 4, 8, 11), fill=(255, 180, 120)); d.rectangle((3, 3, 8, 4), fill=(110, 50, 10))
    for x in (4, 7): im.putpixel((x, 6), (20, 10, 0))
    if i % 2 and i < 16: d.rectangle((4, 9, 7, 10), fill=(140, 0, 0))
    else: d.line((4, 9, 7, 9), fill=(140, 0, 0))
    tiny(im, 15, 1, "MEETING", RED)
    tiny(im, 15, 9, "BLAH BLAH"[:i // 2 + 1], WHITE)
    return im

@scene("arcade", "focus", 24, 80)
def focus(i):
    """Endless runner: don't break the streak."""
    im, d = canvas()
    tiny(im, 16, 0, "FOCUS RUN", ORANGE)
    d.line((0, 15, 51, 15), fill=GRASS)
    for x in range(0, 60, 6):                # ground sliding by
        if 0 <= x - i % 6 < 52: im.putpixel((x - i % 6, 15), GREEN)
    x = 52 - round(i * 60 / 24)              # obstacle crosses once per loop
    d.rectangle((x, 12, x + 3, 14), fill=RED); d.point((x + 1, 11), fill=RED)
    t = (i - 15) / 8                         # jump while it passes under x=2..9
    lift = round(5 * 4 * t * (1 - t)) if 0 < t < 1 else 0
    bitmap(im, 2, 7 - lift, BOT[0 if lift else i // 2 % 2], PAL)
    for k, cx in enumerate((24, 34, 44)):
        im.putpixel(((cx - i * 2) % 52, 7), YELLOW)
    return im

MAIL = ["wwwwwww", "wkwwwkw", "wwkwkww", "wwwkwww", "wwwwwww"]
@scene("arcade", "working", 24, 90)
def working(i):
    """Shooting down the inbox."""
    im, d = canvas()
    for k in range(9): im.putpixel(((k * 23 - i * (1 + k % 2) * 52 // 24) % 52, 6 + k * 5 % 10), (50, 50, 80))
    tiny(im, 12, 0, "WORKING", CYAN)
    bitmap(im, 1, 7, ["cc.....", ".ccc...", "occcccw", ".ccc...", "cc....."], PAL)
    if i % 2: im.putpixel((0, 9), YELLOW)
    if i < 14:
        bitmap(im, 50 - i * 2, 7, MAIL, PAL)
        if i >= 8: d.line((9 + (i - 8) * 3, 9, 11 + (i - 8) * 3, 9), fill=YELLOW)
    elif i < 20:
        r = i - 13
        for a in range(0, 360, 45):
            x, y = 26 + round(r * 1.6 * math.cos(math.radians(a))), 10 + round(r * math.sin(math.radians(a)))
            if y > 5 and y < 16: im.putpixel((x, y), (YELLOW, ORANGE, RED)[min(2, r // 2)])
    if 14 <= i: tiny(im, 38, 8, "+10", GREEN)
    else: bitmap(im, 50 - i * 2 + 18, 7, MAIL, {"w": (120, 120, 140), "k": (0, 0, 0)})
    return im

@scene("arcade", "mummy-only", 16, 130)
def mummy(i):
    """Only one player has the key."""
    im, d = canvas()
    y = (4, 4, 3, 3, 3, 3, 4, 4)[i % 8]
    bitmap(im, 0, y, [".yyy......", "yy.yy.....", "y...yyyyyy", "yy.yy..y.y", ".yyy...y.y"], PAL)
    if i % 16 < 3: bitmap(im, 5, y - 1, [".w.", "www", ".w."], PAL)
    d.rectangle((42, 2, 51, 15), fill=(110, 60, 20), outline=(190, 110, 40))
    d.line((46, 3, 46, 14), fill=(70, 35, 10)); d.rectangle((48, 8, 49, 10), fill=YELLOW)
    text(im, 12, 0, "MUMMY", PINK); text(im, 16, 9, "ONLY", WHITE)
    return im

@scene("arcade", "almost-playtime", 20, [140] * 16 + [400] * 4)
def almost(i):
    """Loading screen stuck at nearly done."""
    im, d = canvas()
    tiny(im, 3, 0, "PLAY LOADING", YELLOW)
    d.rectangle((11, 7, 50, 14), outline=WHITE)
    n = min(11, i)
    for k in range(n):
        d.rectangle((13 + k * 3, 9, 14 + k * 3, 12), fill=mix(ORANGE, GREEN, k / 11))
    if i >= 11 and i % 2: d.rectangle((46, 9, 47, 12), fill=GREEN)
    bitmap(im, 1, 8 - (i % 4 == 0), BOT[i // 2 % 2], PAL)
    return im

@scene("arcade", "playtime", 16, 110)
def play(i):
    """Game on."""
    im, d = canvas()
    cols = (RED, ORANGE, YELLOW, GREEN, CYAN, PINK)
    for k in range(10):
        im.putpixel(((k * 17 + 3) % 52, (k * 7 + i) % 16), shade(cols[k % 6], .55))
    hop = (0, 2, 4, 5, 5, 4, 2, 0)[i % 8]
    d.rectangle((0, 0, 9, 15), fill=(0, 0, 0))
    bitmap(im, 1, 8 - hop, BOT[i // 4 % 2], PAL)
    x = 13
    for k, c in enumerate("GAME ON!"): x = text(im, x, 0, c, cols[(k - i // 2) % 6])
    if i % 8 < 6: tiny(im, 11, 10, "LETS PLAY!", GREEN)
    return im

@scene("arcade", "break", 20, [150] * 16 + [350] * 4)
def coffee(i):
    """Robot recharging on coffee."""
    im, d = canvas()
    tiny(im, 3, 0, "COFFEE BREAK", YELLOW)
    bitmap(im, 1, 8 - (i >= 16 and i % 2), BOT[0], PAL)
    d.rectangle((12, 9, 37, 14), outline=WHITE)
    for k in range(min(8, i // 2 + 1)):
        d.rectangle((14 + k * 3, 11, 14 + k * 3 + 1, 12), fill=mix(RED, GREEN, k / 7))
    mug(im, d, 41, 9, i, WHITE, (120, 60, 20))
    return im

def mug(im, d, x, y, i, china, coffee):
    """Small mug, 10 wide and 6 tall, with three pixels of steam above it."""
    d.rectangle((x, y, x + 6, y + 5), fill=china); d.line((x + 1, y, x + 5, y), fill=coffee)
    d.line((x + 7, y + 1, x + 8, y + 1), fill=china); d.line((x + 9, y + 2, x + 9, y + 3), fill=china); d.line((x + 7, y + 4, x + 8, y + 4), fill=china)
    for k in range(2):
        sway = (i // 2 + k) % 2
        im.putpixel((x + 2 + k * 2 + sway, y - 2), (130, 130, 150)); im.putpixel((x + 3 + k * 2 - sway, y - 3), (80, 80, 95))
