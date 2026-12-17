"""Ulanzi TC002 (Pixbar), 52x16, on its own firmware. Notes: references/tc002.md

A display module has NAME, SIZE, IP_HINT and the functions below. To support another
display, write a module like this one and draw signs at its SIZE.
"""
import base64, json, re, socket, sys, time, urllib.error, urllib.request

NAME = "Ulanzi TC002"
SIZE = (52, 16)
IP_HINT = "the IP is on Ulanzi Studio's device page"
APP = "doorsign"     # one reusable slot, so signs replace each other rather than piling up
PAGE = "sign-"       # prefix for the pages loaded onto the dial

def die(msg):
    sys.exit("error: " + msg)

def _call(ip, path, body=None):
    data = None if body is None else json.dumps(body).encode()
    req = urllib.request.Request(f"http://{ip}{path}", data=data, headers={"Content-Type": "application/json"},
                                 method="GET" if body is None else "POST")
    try:
        with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(req, timeout=8) as r:
            reply = json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as e:
        die(f"clock answered {e.code} to {path}")
    except (OSError, ValueError) as e:
        die(f"can't reach the clock at {ip} ({e}). Check it's on and on the same Wi-Fi. On a Mac, also allow "
            "your terminal under System Settings > Privacy & Security > Local Network.")
    if reply.get("code", 200) != 200:
        die(f"clock refused {path}: {reply.get('message')}")
    return reply

def _put_up(ip, payload):
    _call(ip, f"/api/custom?name={APP}", payload)
    time.sleep(0.4)                                  # let the app register before switching to it
    _call(ip, f"/api/switchDiyApp?name={APP}", {})

def discover():
    """Listen for clocks announcing themselves. Returns {last 4 of the device name: ip}."""
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    if hasattr(socket, "SO_REUSEPORT"):              # Ulanzi Studio may hold the same port
        s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEPORT, 1)
    try:
        s.bind(("", 55555))
    except OSError as e:
        die(f"can't listen for the clock ({e}). Quit Ulanzi Studio and retry, or use 'setup <ip>'.")
    s.settimeout(0.5)
    seen, end = {}, time.time() + 6
    while time.time() < end:
        try:
            data, (ip, _) = s.recvfrom(512)
        except socket.timeout:
            continue
        m = re.match(rb"Ulanzi TC002 ([0-9A-Fa-f]{4})", data)
        if m:
            seen[m.group(1).decode().upper()] = ip
    return seen

def describe(ip):
    """One line about the display. Exits with an error if it can't be reached."""
    b = _call(ip, "/getBase"); b = b.get("data", b)
    return f"{NAME} at {ip}, firmware {b.get('appVer')}"

def _image(raw):
    kind = "gif" if raw[:3] == b"GIF" else "png" if raw[:4] == b"\x89PNG" else die("must be a GIF or PNG")
    b64 = base64.b64encode(raw).decode()
    if len(b64) > 60000:
        die("that image is too big for the clock (60 KB limit once encoded)")
    return {"image": [{"data": f"data:image/{kind};base64,{b64}", "position": [0, 0]}]}

def show_image(ip, raw):
    _put_up(ip, _image(raw))

def clear_pages(ip):
    """Remove the pages load_pages added. Returns how many there were."""
    pages = [n for n in _call(ip, "/api/customList").get("apps", []) if n.startswith(PAGE)]
    for n in pages:
        _call(ip, f"/api/custom?name={n}", {})
    return len(pages)

def load_pages(ip, pages):
    """Give each image its own page, so turning the dial steps through them. {name: image}"""
    bodies = {PAGE + n: _image(raw) for n, raw in pages.items()}    # check them all before changing anything
    clear_pages(ip)
    for n, body in bodies.items():
        _call(ip, f"/api/custom?name={n}", body)
    time.sleep(0.4)
    _call(ip, f"/api/switchDiyApp?name={next(iter(bodies))}", {})

def show_text(ip, msg, color):
    msg = msg.upper()            # the clock's font is missing some lowercase letters
    if not all(32 <= ord(c) < 127 for c in msg):
        die("plain letters, numbers and punctuation only (no emoji or accents)")
    if len(msg) > 8:
        print("note: about 8 characters fit and the clock doesn't scroll; the end may be cut off")
    _put_up(ip, {"text": [{"content": msg, "fontHeight": 10, "align": "center", "valign": "middle", "color": color}]})

def show_countdown(ip, minutes, share, color, first):
    """Minutes on top, shrinking bar below. Only the first call brings it to the front."""
    body = {"text": [{"content": f"{minutes} MIN", "fontHeight": 10, "align": "center", "valign": "middle",
                      "rect": [0, 0, 52, 11], "color": "#FFFFFF"}],
            "draw": [{"df": [0, 12, 52, 4, "#1A1A20"]}, {"df": [0, 12, max(1, round(52 * share)), 4, color]}]}
    if first:
        _put_up(ip, body)
    else:
        _call(ip, f"/api/custom?name={APP}", body)

def clear(ip):
    _call(ip, f"/api/custom?name={APP}", {})
    _call(ip, "/switchApp", {"type": "tools", "index": 1})

def cycling(ip):
    """Seconds between automatic screen changes, 0 for off."""
    return _call(ip, "/getConfig").get("carouselSpeed", 0)

def stop_cycling(ip):
    cfg = {k: v for k, v in _call(ip, "/getConfig").items() if k not in ("code", "message")}
    _call(ip, "/setConfig", {**cfg, "carouselSpeed": 0})
