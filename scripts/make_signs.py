#!/usr/bin/env python3
"""Draw the animated 52x16 signs as GIFs. Needs Pillow (pip install pillow).

  make_signs.py                          rebuild every theme
  make_signs.py --theme arcade focus     rebuild one sign
  make_signs.py --theme arcade focus --out DIR --preview DIR
--preview also writes enlarged LED-style versions to look at on a normal screen.
Each file in themes/ is one theme; any new .py file there is picked up.
"""
import argparse, glob, importlib, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from PIL import Image, ImageDraw
from combine import combine
from gif import save
from pixels import H, SCENES, W

for p in sorted(glob.glob(os.path.join(HERE, "themes", "*.py"))):
    importlib.import_module("themes." + os.path.basename(p)[:-3])

def led_preview(im, s=12):
    big = Image.new("RGB", (W * s, H * s), (10, 10, 12)); d = ImageDraw.Draw(big)
    for y in range(H):
        for x in range(W):
            c = im.getpixel((x, y))
            d.rectangle((x*s+1, y*s+1, x*s+s-2, y*s+s-2), fill=c if any(c) else (22, 22, 26))
    return big

def build(theme, name, out, preview=None):
    f, n, ms = SCENES[theme][name]
    frames = [f(i) for i in range(n)]
    os.makedirs(out, exist_ok=True)
    path = os.path.join(out, name + ".gif")
    save(frames, path, ms)
    if preview:
        os.makedirs(preview, exist_ok=True)
        save([led_preview(x) for x in frames], os.path.join(preview, f"{theme}-{name}.gif"), ms)
    return path

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("names", nargs="*"); p.add_argument("--theme", choices=list(SCENES))
    p.add_argument("--out", help="folder for the GIFs; default is assets/signs/<theme>"); p.add_argument("--preview")
    a = p.parse_args()
    if a.out and not a.theme:
        p.error("--out needs --theme, because themes share sign names")
    for t in [a.theme] if a.theme else SCENES:
        for n in a.names or SCENES[t]:
            if n not in SCENES[t]:
                p.error(f"{t} has no sign called {n}; it has {', '.join(SCENES[t])}")
            path = build(t, n, a.out or os.path.join(HERE, "..", "assets", "signs", t), a.preview)
            print(f"{t}/{n}: {os.path.getsize(path)} bytes")
        if not a.names and not a.out:        # ready-made "busy, but Mum can come in" pairs
            d = os.path.join(HERE, "..", "assets", "signs", t)
            for n in ("recording", "meeting", "focus", "working", "break"):
                combine([os.path.join(d, x + ".gif") for x in (n, "mummy-only")], os.path.join(d, n + "+mummy-only.gif"))
