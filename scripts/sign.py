#!/usr/bin/env python3
"""Use a pixel display as a door sign over the home network. Standard library only.

  sign.py find                     look for the display and remember its address
  sign.py setup 192.168.1.50       remember an address you already know
  sign.py list                     signs and themes available
  sign.py theme arcade             choose the look: arcade, vintage, station or classic
  sign.py show recording           put a sign up (name, or path to a GIF/PNG)
  sign.py show focus mummy-only    two-stage sign that alternates between them
  sign.py countdown 20             minutes left and a shrinking bar, then "playtime"
  sign.py dial                     put arcade and vintage signs on the display's own dial
  sign.py dial station             choose the themes; "dial off" removes them
  sign.py sound off                mute the jingles (on, off, or a volume from 1 to 100)
  sign.py message "HAPPY BIRTHDAY NAN"      your own words, drawn in the current theme
  sign.py message "BACK AT 3" --save back  keep it, so "show back" works from now on
  sign.py text "BACK AT 3" --color "#FFD200"
  sign.py clear                    take the sign down
  sign.py hold                     stop the display cycling away from the sign
  sign.py status                   check the connection
Address order: --ip, then $PIXEL_SIGN_IP, then the remembered one.
"""
import argparse, glob, json, math, os, re, shutil, subprocess, sys, tempfile, time
from displays import tc002 as display     # the only one so far

CONF = os.path.expanduser("~/.config/pixel-sign/config.json")
SIGNS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "signs")
SOUNDS = os.path.join(SIGNS, "..", "sounds")
MINE = os.path.expanduser("~/.config/pixel-sign/signs")   # the user's own additions

def die(msg):
    sys.exit("error: " + msg)

def settings():
    try:
        with open(CONF) as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}

def remember(**new):
    merged = {**settings(), **new}                   # read before opening for writing empties the file
    os.makedirs(os.path.dirname(CONF), exist_ok=True)
    with open(CONF, "w") as f:
        json.dump(merged, f)

def themes():
    return sorted(d for d in os.listdir(SIGNS) if os.path.isdir(os.path.join(SIGNS, d)))

def signs(theme=None):
    """name -> file. The user's own signs win, whatever the theme."""
    theme = theme or settings().get("theme", "arcade")
    if theme not in themes():
        die(f"no theme called '{theme}'. Have: {', '.join(themes())}")
    return {os.path.splitext(os.path.basename(p))[0]: p for d in (os.path.join(SIGNS, theme), MINE)
            for p in sorted(glob.glob(os.path.join(d, "*.gif")) + glob.glob(os.path.join(d, "*.png")))}

def address(a):
    if a.ip or os.environ.get("PIXEL_SIGN_IP"):
        return a.ip or os.environ["PIXEL_SIGN_IP"]
    if settings().get("ip"):
        return settings()["ip"]
    die(f"no display address yet. Run 'find', or 'setup <ip>' ({display.IP_HINT}).")

def find(a):
    seen = display.discover()
    if not seen:
        die(f"no {display.NAME} heard. Run 'setup <ip>' instead ({display.IP_HINT}).")
    for tail, ip in seen.items():
        print(f"{display.NAME} {tail} at {ip}")
    match = [ip for tail, ip in seen.items() if not a.id or tail == a.id.upper()]
    if len(match) == 1:
        remember(ip=match[0]); print("remembered", match[0])
    else:
        print("run 'setup <ip>' to pick one")

def setup(a):
    print(display.describe(a.address)); remember(ip=a.address); print("remembered", a.address)

DIAL = ("recording", "meeting", "focus", "focus+mummy-only", "working", "break", "mummy-only", "almost-playtime", "playtime")

def dial(a):
    if a.themes == ["off"]:
        print("removed", display.clear_pages(address(a)), "signs from the dial"); return
    pages = {}
    for t in a.themes or ["arcade", "vintage"]:
        have = signs(t)
        for n in DIAL:
            with open(have[n], "rb") as f:
                pages[f"{t}-{n}".replace("+", "-")] = f.read()
    ip = address(a)
    display.load_pages(ip, pages); warn_if_cycling(ip)
    print(f"loaded {len(pages)} signs; turn the dial to step through them")

def warn_if_cycling(ip):
    speed = display.cycling(ip)
    if speed:
        print(f"note: the display changes screens every {speed}s, so the sign won't stay up. Run 'hold' to stop that.")

def put_file(ip, path):
    with open(path, "rb") as f:
        display.show_image(ip, f.read())

def play(name, quiet=False):
    """Play a sign's jingle on this computer. The TC002's firmware can't be sent sounds.
    Waits for the end, so a recording sign's jingle is never still playing when you hit record."""
    vol = settings().get("sound", 60)
    path = next((p for d in (MINE, SOUNDS) if os.path.isfile(p := os.path.join(d, name + ".wav"))), None)
    if quiet or not vol or not path:
        return
    player = (["afplay", "-v", str(vol / 100)] if shutil.which("afplay") else
              ["paplay", f"--volume={int(vol * 655.36)}"] if shutil.which("paplay") else
              ["aplay", "-q"] if shutil.which("aplay") else None)
    if player:
        try:
            subprocess.run([*player, path], timeout=10, stderr=subprocess.DEVNULL)
        except (OSError, subprocess.SubprocessError):
            pass                                     # a missing sound shouldn't stop the sign

def sound(a):
    if a.level:
        vol = {"on": 60, "off": 0}.get(a.level, int(a.level) if a.level.isdigit() else -1)
        if not 0 <= vol <= 100:
            die("use on, off, or a volume from 1 to 100")
        remember(sound=vol)
    vol = settings().get("sound", 60)
    print("sound:", f"on, volume {vol}" if vol else "off")

def locate(name, have):
    path = have.get(name) or (name if os.path.isfile(name) else None)
    return path or die(f"no sign called '{name}'. Have: {', '.join(n for n in have if '+' not in n)}")

def show(a):
    have = signs(a.theme)
    paths = [locate(n, have) for n in a.names]
    path = paths[0] if len(paths) == 1 else have.get("+".join(a.names))
    if not path:                                     # a pair that isn't ready-made
        try:
            from combine import combine
        except ImportError:
            die("mixing these signs needs Pillow: pip install pillow")
        path = combine(paths, os.path.join(tempfile.mkdtemp(), "mix.gif"))
    ip = address(a)
    put_file(ip, path); warn_if_cycling(ip)
    print("showing", " + ".join(a.names), flush=True)
    play(a.names[0], a.quiet)

def tick(ip, left, total, first=False):
    share = left / total
    color = "#FF8200" if share > .5 else "#FFD200" if share > .15 else "#28E650"
    display.show_countdown(ip, max(1, math.ceil(left / 60)), share, color, first)

def countdown(a):
    if not 0 < a.minutes <= 600:
        die("minutes must be between 0 and 600")
    ip, total, warned = address(a), a.minutes * 60, a.minutes <= 1
    after = None if a.then == "none" else locate(a.then, signs(a.theme))
    end = time.time() + total
    tick(ip, total, total, first=True); warn_if_cycling(ip)
    print(f"counting down {a.minutes:g} minutes; keep this running (Ctrl-C stops it)", flush=True)
    try:
        while (left := end - time.time()) > 0:
            time.sleep(min(left, 10))
            left = end - time.time()
            if left <= 60 and not warned:
                warned = True; play("almost-playtime", a.quiet)
                left = end - time.time()
            if left > 0:
                try:
                    tick(ip, left, total)
                except SystemExit as e:              # a Wi-Fi blip shouldn't end the countdown
                    print(e, file=sys.stderr)
    except KeyboardInterrupt:
        sys.exit("\nstopped; the last time is still showing ('clear' removes it)")
    if after:
        put_file(ip, after); print("time's up, showing", a.then, flush=True); play(a.then, a.quiet)
    else:
        clear(a)

def theme(a):
    if a.name:
        signs(a.name); remember(theme=a.name)
    print("theme:", settings().get("theme", "arcade"), "| available:", ", ".join(themes()))

def text(a):
    if not re.fullmatch(r"#[0-9A-Fa-f]{6}", a.color):
        die("color must look like #FFD200")
    ip = address(a)
    display.show_text(ip, a.message, a.color); warn_if_cycling(ip)
    print("showing", a.message)

def message(a):
    if a.save:
        if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", a.save):
            die("a sign's name can use small letters, numbers and dashes")
        if any(os.path.exists(os.path.join(SIGNS, t, a.save + ".gif")) for t in themes()):
            die(f"'{a.save}' is a built-in sign; pick another name")
    signs(a.theme)                                   # rejects an unknown theme
    try:
        from message import message as draw
    except ImportError:
        die("message needs Pillow: pip install pillow. 'text' works without it")
    if a.save:
        os.makedirs(MINE, exist_ok=True)
    path = os.path.join(MINE if a.save else tempfile.mkdtemp(), (a.save or "message") + ".gif")
    try:
        draw(a.message, a.theme or settings().get("theme", "arcade"), path)
    except ValueError as e:
        die(str(e))
    if a.save:
        print(f"saved; 'show {a.save}' puts it up again")
    ip = address(a)
    put_file(ip, path); warn_if_cycling(ip)
    print("showing", a.message)

def clear(a):
    display.clear(address(a)); print("cleared")

def hold(a):
    ip = address(a)
    old = display.cycling(ip)
    display.stop_cycling(ip); print(f"screen cycling is off (was {old}s)")

def status(a):
    print(display.describe(address(a)))

def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--ip"); sub = p.add_subparsers(dest="cmd", required=True)
    f = sub.add_parser("find"); f.add_argument("--id", help="last 4 characters of the device name"); f.set_defaults(fn=find)
    s = sub.add_parser("setup"); s.add_argument("address"); s.set_defaults(fn=setup)
    sub.add_parser("list").set_defaults(fn=lambda a: print("\n".join(n for n in signs() if "+" not in n)))
    s = sub.add_parser("show"); s.add_argument("names", nargs="+"); s.add_argument("--theme")
    s.add_argument("--quiet", action="store_true", help="no jingle this time"); s.set_defaults(fn=show)
    s = sub.add_parser("countdown"); s.add_argument("minutes", type=float); s.add_argument("--theme")
    s.add_argument("--quiet", action="store_true")
    s.add_argument("--then", default="playtime", help="sign to show at the end, or 'none'"); s.set_defaults(fn=countdown)
    s = sub.add_parser("theme"); s.add_argument("name", nargs="?"); s.set_defaults(fn=theme)
    s = sub.add_parser("dial"); s.add_argument("themes", nargs="*"); s.set_defaults(fn=dial)
    s = sub.add_parser("sound"); s.add_argument("level", nargs="?"); s.set_defaults(fn=sound)
    t = sub.add_parser("text"); t.add_argument("message"); t.add_argument("--color", default="#FFFFFF"); t.set_defaults(fn=text)
    m = sub.add_parser("message"); m.add_argument("message"); m.add_argument("--theme")
    m.add_argument("--save", metavar="NAME", help="keep it as a sign with this name"); m.set_defaults(fn=message)
    for n, fn in (("clear", clear), ("hold", hold), ("status", status)):
        sub.add_parser(n).set_defaults(fn=fn)
    a = p.parse_args(); a.fn(a)

if __name__ == "__main__":
    main()
