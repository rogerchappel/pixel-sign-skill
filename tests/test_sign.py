"""Runs the real command line against a pretend TC002. No hardware needed."""
import base64, io, json, os, subprocess, sys, tempfile, threading, unittest, wave
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlparse
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
SIGN = os.path.join(ROOT, "scripts", "sign.py")

class Clock(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def reply(self, x, code=200):
        b = json.dumps(x).encode(); self.send_response(code)
        self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)
    def do_GET(self):
        s = self.server
        self.reply({"/getConfig": s.config, "/getBase": {"appVer": "1.1.1"},
                    "/api/customList": {"apps": list(s.apps)}}[self.path])
    def do_POST(self):
        s, u = self.server, urlparse(self.path)
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        name = parse_qs(u.query).get("name", [None])[0]
        if u.path == "/api/custom":
            s.apps.pop(name, None)
            if body: s.apps[name] = body
        elif u.path == "/api/switchDiyApp":
            if name not in s.apps: return self.reply({"code": 404, "message": "custom app not found"}, 404)
            s.front = name
        elif u.path == "/switchApp": s.front = body
        elif u.path == "/setConfig": s.config = body
        self.reply({"code": 200, "message": "ok"})

class T(unittest.TestCase):
    def setUp(self):
        self.s = HTTPServer(("127.0.0.1", 0), Clock)
        self.s.apps, self.s.front, self.s.config = {}, None, {"carouselSpeed": 0, "volume": 4}
        threading.Thread(target=self.s.serve_forever, daemon=True).start()
        self.home, self.bin = tempfile.mkdtemp(), tempfile.mkdtemp()
        fake = os.path.join(self.bin, "afplay")      # records what would have been played
        with open(fake, "w") as f: f.write(f'#!/bin/sh\necho "$@" >> "{self.bin}/played"\n')
        os.chmod(fake, 0o755)
    def played(self):
        try:
            with open(os.path.join(self.bin, "played")) as f: return [os.path.basename(x.strip()) for x in f]
        except OSError: return []
    def tearDown(self): self.s.shutdown(); self.s.server_close()
    def run_(self, *a, ip=True):
        env = {k: v for k, v in os.environ.items() if k != "PIXEL_SIGN_IP"}; env["HOME"] = self.home
        env["PATH"] = self.bin + os.pathsep + env["PATH"]
        pre = ["--ip", f"127.0.0.1:{self.s.server_port}"] if ip else []
        return subprocess.run([sys.executable, SIGN, *pre, *a], capture_output=True, text=True, env=env)
    def test_every_sign_shows_and_fits(self):
        from PIL import Image
        names = self.run_("list").stdout.split(); self.assertEqual(len(names), 12)
        sets = [[n] for n in names] + [["focus", "mummy-only"], ["working", "almost-playtime"], ["break", "mummy-only"]]
        for theme in ("vintage", "station", "arcade", "classic"):
            for n in sets:
                r = self.run_("show", *n, "--theme", theme); self.assertEqual(r.returncode, 0, r.stderr)
                self.assertEqual(self.s.front, "doorsign")
                im = Image.open(io.BytesIO(base64.b64decode(self.s.apps["doorsign"]["image"][0]["data"].split(",")[1])))
                self.assertEqual(im.size, (52, 16)); self.assertTrue(1 < im.n_frames <= 50, (theme, n, im.n_frames))
        self.assertEqual(list(self.s.apps), ["doorsign"])
    def test_text_is_capitals(self):
        self.assertEqual(self.run_("text", "back at 3").returncode, 0)
        self.assertEqual(self.s.apps["doorsign"]["text"][0]["content"], "BACK AT 3")
    def test_message(self):
        from PIL import Image
        for theme in ("vintage", "station", "arcade", "classic"):
            for words in ("Hi", "Mum & Dad\u2019s 1st, yes: 2-3 ok?!", "DOGS ONLY " * 5):
                r = self.run_("message", words, "--theme", theme); self.assertEqual(r.returncode, 0, r.stderr)
                im = Image.open(io.BytesIO(base64.b64decode(self.s.apps["doorsign"]["image"][0]["data"].split(",")[1])))
                self.assertEqual(im.size, (52, 16)); self.assertLessEqual(im.n_frames, 50)
        for words in ("", "caf\u00e9", "CONGRATULATIONS", "WORD " * 60):
            r = self.run_("message", words); self.assertEqual(r.returncode, 1); self.assertTrue(r.stderr.startswith("error:"), r.stderr)
    def test_saved_message_is_a_sign(self):
        self.assertEqual(self.run_("message", "HI NAN", "--save", "nan").returncode, 0)
        self.assertIn("nan", self.run_("list").stdout.split())
        self.assertEqual(self.run_("show", "christmas", "nan").returncode, 0)
        for name in ("recording", "../oops", "a+b"):
            self.assertEqual(self.run_("message", "HI", "--save", name).returncode, 1, name)
    def test_bad_input(self):
        self.assertIn("no sign called", self.run_("show", "nope").stderr)
        self.assertNotEqual(self.run_("text", "caf\u00e9").returncode, 0)
        self.assertIn("no display address", self.run_("status", ip=False).stderr)
    def test_dial_replaces_only_its_own_pages(self):
        self.s.apps = {"someone-elses": {}, "sign-old": {}}
        r = self.run_("dial"); self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(len(self.s.apps), 19); self.assertNotIn("sign-old", self.s.apps)
        self.assertEqual(self.s.front, "sign-arcade-recording")
        self.run_("dial", "station"); self.assertEqual(len(self.s.apps), 10)
        self.assertNotEqual(self.run_("dial", "nope").returncode, 0); self.assertEqual(len(self.s.apps), 10)
        self.run_("dial", "off"); self.assertEqual(list(self.s.apps), ["someone-elses"])
    def test_clear(self):
        self.run_("show", "focus"); self.assertEqual(self.run_("clear").returncode, 0)
        self.assertEqual(self.s.apps, {}); self.assertEqual(self.s.front, {"type": "tools", "index": 1})
    def test_hold_keeps_other_settings(self):
        self.s.config["carouselSpeed"] = 30
        self.assertIn("won't stay up", self.run_("show", "focus").stdout)
        self.run_("hold"); self.assertEqual(self.s.config, {"carouselSpeed": 0, "volume": 4})
    def test_countdown_ends_on_playtime(self):
        r = self.run_("countdown", "0.02"); self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("image", self.s.apps["doorsign"])
    def test_frames_are_complete(self):
        """Partial frames show blank pixels on the real clock."""
        import glob
        for path in glob.glob(os.path.join(ROOT, "assets", "signs", "*", "*.gif")):
            with open(path, "rb") as f: d = f.read()
            i = 13 + (3 << ((d[10] & 7) + 1))
            while d[i] != 0x3B:
                if d[i] == 0x21:
                    if d[i + 1] == 0xF9: self.assertEqual(d[i + 3] & 1, 0, path)
                    i += 2
                else:
                    self.assertEqual(d[i + 1:i + 10], bytes([0, 0, 0, 0, 52, 0, 16, 0, 0]), path); i += 11
                while d[i]: i += d[i] + 1
                i += 1
    def test_sounds(self):
        self.run_("show", "focus", "mummy-only"); self.assertEqual(self.played(), ["focus.wav"])
        self.run_("show", "focus", "--quiet"); self.assertEqual(len(self.played()), 1)
        self.run_("sound", "off"); self.run_("show", "focus"); self.assertEqual(len(self.played()), 1)
        self.run_("sound", "on"); self.run_("countdown", "0.02"); self.assertEqual(self.played()[-1], "playtime.wav")
        self.assertNotEqual(self.run_("sound", "200").returncode, 0)
    def test_every_sign_has_a_short_sound(self):
        for n in self.run_("list").stdout.split():
            with wave.open(os.path.join(ROOT, "assets", "sounds", n + ".wav")) as w:
                self.assertTrue(.3 < w.getnframes() / w.getframerate() < 2.5, n)
    def test_theme_is_kept_with_address(self):
        self.run_("theme", "station"); self.run_("setup", f"127.0.0.1:{self.s.server_port}", ip=False)
        self.assertIn("theme: station", self.run_("theme").stdout)
        self.assertNotEqual(self.run_("theme", "nope").returncode, 0)
    def test_setup_remembers(self):
        self.assertEqual(self.run_("setup", f"127.0.0.1:{self.s.server_port}", ip=False).returncode, 0)
        self.assertEqual(self.run_("status", ip=False).returncode, 0)

if __name__ == "__main__":
    unittest.main()
