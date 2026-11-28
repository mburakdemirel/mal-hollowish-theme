"""Terminal dev panel (stdlib curses, nothing to install). Run it through ./dev.sh [port].

Starts serve.py and shows its log, the CSS state and git status.
"""

import base64
import curses
import json
import os
import re
import shutil
import signal
import socket
import subprocess
import sys
import tempfile
import threading
import time
from collections import deque
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CSS = ROOT / "hollowish.css"
PAGE = ROOT / "preview" / "index.html"
COVERS = ROOT / "preview" / "covers"
KEYS = [("s", "start/stop"), ("r", "restart"), ("o", "open"), ("c", "copy CSS"), ("b", "rebuild preview"), ("x", "clear log"), ("q", "quit")]


def lan_ip():
    # connecting a UDP socket sends nothing, it only picks the outgoing interface
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        try:
            s.connect(("192.0.2.1", 9))
            return s.getsockname()[0]
        except OSError:
            return None


def port_taken(port):
    with socket.socket() as s:
        s.settimeout(0.2)
        return s.connect_ex(("127.0.0.1", port)) == 0


class Panel:
    def __init__(self, port):
        self.port = port
        self.url = f"http://localhost:{port}"
        self.lan = lan_ip()
        self.log = deque(maxlen=500)
        self.proc = None
        self.stopping = False
        self.busy = False
        self.git = []
        self.git_at = 0
        self.css_mtime = None
        self.css_info = ""

    def say(self, text, kind="info"):
        self.log.append((time.strftime("%H:%M:%S"), text, kind))

    # ---- server ----
    def running(self):
        return self.proc is not None and self.proc.poll() is None

    def start(self):
        if self.running():
            return
        if port_taken(self.port):
            return self.say(f"port {self.port} is already in use, try ./dev.sh {self.port + 1}", "bad")
        self.stopping = False
        self.proc = subprocess.Popen([sys.executable, "-u", str(ROOT / "serve.py"), str(self.port)], cwd=ROOT, text=True,
                                     errors="replace", stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        threading.Thread(target=self.pump, args=(self.proc,), daemon=True).start()

    def pump(self, proc):
        for line in proc.stdout:
            self.say(line.rstrip())
        code = proc.wait()
        if proc is self.proc and not self.stopping:
            self.say(f"server exited ({code}), press s to start it again", "bad")

    def stop(self):
        if not self.running():
            return
        self.stopping = True
        self.proc.terminate()
        try:
            self.proc.wait(2)
        except subprocess.TimeoutExpired:
            self.proc.kill()
            self.proc.wait()
        self.say("server stopped")

    # ---- actions ----
    def open(self):
        if not self.running():
            self.start()
        tool = shutil.which("xdg-open") or shutil.which("open")
        if not tool or (sys.platform == "linux" and not (os.environ.get("DISPLAY") or os.environ.get("WAYLAND_DISPLAY"))):
            return self.say(f"no desktop here, open {self.url} yourself", "bad")
        subprocess.Popen([tool, self.url], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
        self.say(f"opened {self.url}", "good")

    def copy(self):
        css = CSS.read_bytes()
        for need, cmd in (("WAYLAND_DISPLAY", ["wl-copy"]), ("DISPLAY", ["xclip", "-selection", "clipboard"]), (None, ["pbcopy"])):
            if (need and not os.environ.get(need)) or not shutil.which(cmd[0]):
                continue
            try:
                # no pipes on the output: xclip stays alive to serve the clipboard
                subprocess.run(cmd, input=css, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True, timeout=3)
                return self.say(f"CSS copied with {cmd[0]}, paste it into MAL's Custom CSS", "good")
            except (OSError, subprocess.SubprocessError):
                pass
        # no clipboard tool (e.g. SSH): ask the terminal itself; it gives no confirmation
        seq = b"\033]52;c;" + base64.b64encode(css) + b"\a"
        if os.environ.get("TMUX"):
            seq = b"\033Ptmux;" + seq.replace(b"\033", b"\033\033") + b"\033\\"
        sys.stdout.buffer.write(seq)
        sys.stdout.buffer.flush()
        self.say("CSS sent to the terminal clipboard (works if it supports OSC 52)")

    def rebuild(self):
        if not self.busy:
            self.busy = True
            threading.Thread(target=self.rebuild_job, daemon=True).start()

    def rebuild_job(self):
        """Runs build_preview.py again with the entries and covers already in preview/."""
        try:
            line = next(x for x in PAGE.read_text().splitlines() if x.startswith("const ITEMS = "))
            with tempfile.TemporaryDirectory() as tmp:
                items = Path(tmp) / "items.json"
                items.write_text(json.dumps(json.loads(line[len("const ITEMS = "):].rstrip(";"))))
                # build copies covers into preview/covers, so it can't read from there directly
                shutil.copytree(COVERS, Path(tmp) / "covers")
                r = subprocess.run([sys.executable, str(ROOT / "build_preview.py"), str(items), str(Path(tmp) / "covers")],
                                   cwd=ROOT, text=True, capture_output=True, stdin=subprocess.DEVNULL)
            if r.returncode:
                self.say("rebuild failed: " + (r.stderr.strip().splitlines() or ["unknown error"])[-1], "bad")
            else:
                self.say("preview rebuilt", "good")
        except StopIteration:
            self.say("rebuild failed: no entries in preview/index.html", "bad")
        except (OSError, ValueError, shutil.Error) as e:
            self.say(f"rebuild failed: {e}", "bad")
        finally:
            self.busy = False

    # ---- state ----
    def poll(self):
        try:
            mtime = CSS.stat().st_mtime_ns
            if mtime != self.css_mtime:
                css = CSS.read_text()
                self.css_info = f"{len(css.encode()) / 1024:.1f} KB, {css.count(chr(10))} lines"
                code = re.sub(r'/\*.*?\*/|"[^"\n]*"', "", css, flags=re.S)
                if code.count("{") != code.count("}"):
                    self.css_info += "  (unbalanced braces)"
                    self.say("hollowish.css: unbalanced braces", "bad")
                elif self.css_mtime:
                    self.say("hollowish.css saved", "good")
                self.css_mtime = mtime
        except OSError:
            self.css_info, self.css_mtime = "missing", None
        if time.monotonic() - self.git_at > 2:
            self.git_at = time.monotonic()
            try:
                r = subprocess.run(["git", "--no-optional-locks", "status", "-sb"], cwd=ROOT, text=True, capture_output=True, stdin=subprocess.DEVNULL, timeout=2)
                self.git = r.stdout.splitlines()
            except (OSError, subprocess.SubprocessError):
                self.git = []

    # ---- screen ----
    def draw(self, scr):
        scr.erase()
        h, w = scr.getmaxyx()

        def put(y, x, text, attr=0):
            if 0 <= y < h and x < w - 1:
                try:
                    scr.addnstr(y, x, text.replace("\0", ""), w - x - 1, attr)
                except curses.error:
                    pass

        pink, mint, red, sky, dim = (curses.color_pair(i) for i in range(1, 6))
        color = {"good": mint, "bad": red, "info": 0}
        up = self.running()
        put(0, 2, "◉ hollowish dev", pink | curses.A_BOLD)
        put(2, 2, "server", dim)
        put(2, 11, "● running" if up else "○ stopped", (mint if up else red) | curses.A_BOLD)
        if up:
            put(2, 23, self.url + (f"   http://{self.lan}:{self.port}" if self.lan else ""), sky)
        put(3, 2, "css", dim)
        put(3, 11, self.css_info, red if "unbalanced" in self.css_info or self.css_info == "missing" else 0)
        put(4, 2, "git", dim)
        changed = [x[3:] for x in self.git[1:]]
        put(4, 11, (self.git[0].removeprefix("## ") if self.git else "-") + (f"   {len(changed)} changed: {', '.join(changed)}" if changed else "   clean" if self.git else ""))
        # keys wrap onto as many rows as the width needs
        rows, x = [[]], 2
        for k, label in KEYS:
            size = len(k) + len(label) + 4
            if rows[-1] and x + size > w:
                rows.append([])
                x = 2
            rows[-1].append((x, k, label))
            x += size
        top = h - len(rows)
        put(6, 2, "─" * max(0, w - 4), dim)
        space = top - 8
        for i, (at, text, kind) in enumerate(list(self.log)[-space:] if space > 0 else []):
            put(7 + i, 2, at, dim)
            put(7 + i, 12, text, color[kind])
        for i, row in enumerate(rows):
            for x, k, label in row:
                put(top + i, x, k, pink | curses.A_BOLD)
                put(top + i, x + 2, label)
        scr.refresh()

    def run(self, scr):
        try:
            curses.curs_set(0)
        except curses.error:
            pass
        curses.use_default_colors()
        for i, c in enumerate((curses.COLOR_MAGENTA, curses.COLOR_GREEN, curses.COLOR_RED, curses.COLOR_CYAN, curses.COLOR_BLUE), 1):
            curses.init_pair(i, c, -1)
        scr.timeout(200)
        actions = {"s": lambda: self.stop() if self.running() else self.start(), "r": lambda: (self.stop(), self.start()),
                   "o": self.open, "c": self.copy, "b": self.rebuild, "x": self.log.clear}
        self.start()
        while True:
            self.poll()
            self.draw(scr)
            key = scr.getch()
            ch = chr(key).lower() if 0 < key < 256 else ""
            if ch == "q":
                return
            if ch in actions:
                try:
                    actions[ch]()
                except OSError as e:
                    self.say(str(e), "bad")


def main():
    if not sys.stdin.isatty() or not sys.stdout.isatty():
        sys.exit("dev.sh needs a terminal. For the server alone: python3 serve.py")
    try:
        port = int(sys.argv[1]) if len(sys.argv) > 1 else 8765
        assert 0 < port < 65536
    except (ValueError, AssertionError):
        sys.exit("usage: ./dev.sh [port]")
    panel = Panel(port)
    for s in (signal.SIGTERM, signal.SIGHUP):
        signal.signal(s, lambda *_: sys.exit(0))
    try:
        curses.wrapper(panel.run)
    except KeyboardInterrupt:
        pass
    finally:
        panel.stop()


main()
