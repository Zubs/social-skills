"""Photographs a web page at exact moments, as a video or as single frames. Works on Windows, macOS and Linux.

Usage: render.py <page.html> <frames per second> <start> <end> <output.mov, or a folder for single frames> [width height]
The page defines render(seconds) and draws that exact moment. For a still image, use a folder with 1 0 1.
Needs Chrome, Edge or Chromium. Set BROWSER_PATH if yours is not found.
"""
import base64
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
from pathlib import Path

import websocket

LOAD = """(async () => {
  if (document.readyState !== "complete") await new Promise((done) => addEventListener("load", done));
  await Promise.all([...document.fonts].map((font) => font.load()));
  await Promise.all([...document.images].map((image) => image.decode()));
})()"""


def find_browser():
    chosen = os.environ.get("BROWSER_PATH")
    if chosen:
        return shutil.which(chosen) or sys.exit(f"BROWSER_PATH is not a program: {chosen}")
    for name in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "microsoft-edge", "chrome", "msedge"):
        if shutil.which(name):
            return shutil.which(name)
    places = [
        Path(root) / app
        for root in (os.environ.get(key) for key in ("PROGRAMFILES", "PROGRAMFILES(X86)", "LOCALAPPDATA")) if root
        for app in ("Google/Chrome/Application/chrome.exe", "Microsoft/Edge/Application/msedge.exe", "Chromium/Application/chrome.exe")
    ] + [
        Path(root) / f"{app}.app/Contents/MacOS/{app}"
        for root in ("/Applications", Path.home() / "Applications")
        for app in ("Google Chrome", "Microsoft Edge", "Chromium")
    ]
    for place in places:
        if place.is_file():
            return str(place)
    sys.exit("No Chrome, Edge or Chromium found. Install one, or set BROWSER_PATH to it.")


class Browser:
    """A private headless browser, driven over the DevTools protocol."""

    def __init__(self, width, height):
        self.profile = tempfile.mkdtemp(prefix="render-")
        self.socket = None
        self.count = 0
        self.session = None
        command = [
            find_browser(), "--headless=new", "--remote-debugging-port=0", f"--user-data-dir={self.profile}",
            "--no-first-run", "--no-default-browser-check", "--disable-extensions", "--hide-scrollbars",
            "--force-color-profile=srgb", "--allow-file-access-from-files",
        ]
        # Chrome's sandbox refuses to start as root, which is the usual user in a container.
        if hasattr(os, "geteuid") and os.geteuid() == 0:
            command.append("--no-sandbox")
        self.process = subprocess.Popen(
            command + ["about:blank"], stdout=subprocess.DEVNULL, stderr=subprocess.PIPE,
            text=True, encoding="utf-8", errors="replace")
        try:
            self.socket = websocket.create_connection(self.address(), timeout=60, suppress_origin=True)
            target = self.call("Target.createTarget", url="about:blank")["targetId"]
            self.session = self.call("Target.attachToTarget", targetId=target, flatten=True)["sessionId"]
            self.call("Emulation.setDeviceMetricsOverride", width=width, height=height, deviceScaleFactor=1, mobile=False)
        except BaseException:
            self.close()
            raise

    def address(self):
        timer = threading.Timer(60, self.process.kill)
        timer.start()
        lines = []
        for line in self.process.stderr:
            lines.append(line)
            found = re.search(r"DevTools listening on (ws://\S+)", line)
            if found:
                timer.cancel()
                # Keep reading, or the browser stops when the pipe is full.
                threading.Thread(target=self.process.stderr.read, daemon=True).start()
                return found.group(1)
        timer.cancel()
        sys.exit("The browser did not start:\n" + "".join(lines[-10:]))

    def call(self, method, **params):
        self.count += 1
        message = {"id": self.count, "method": method, "params": params}
        if self.session:
            message["sessionId"] = self.session
        self.socket.send(json.dumps(message))
        while True:
            reply = json.loads(self.socket.recv())
            if reply.get("id") == self.count:
                if "error" in reply:
                    sys.exit(f"{method}: {reply['error']['message']}")
                return reply["result"]

    def run(self, script):
        reply = self.call("Runtime.evaluate", expression=script, awaitPromise=True)
        if "exceptionDetails" in reply:
            problem = reply["exceptionDetails"]
            sys.exit(f"{script[:60]}: {problem.get('exception', {}).get('description', problem['text'])}")

    def open(self, page):
        reply = self.call("Page.navigate", url=page.resolve().as_uri())
        if reply.get("errorText"):
            sys.exit(f"{page}: {reply['errorText']}")
        self.run(LOAD)

    def picture(self):
        return base64.b64decode(self.call("Page.captureScreenshot", format="png", optimizeForSpeed=True)["data"])

    def close(self):
        if self.socket:
            try:
                self.session = None
                self.call("Browser.close")
                self.process.wait(10)
            except (Exception, SystemExit):
                pass
            self.socket.close()
        if self.process.poll() is None:
            self.process.kill()
        self.process.wait()
        shutil.rmtree(self.profile, ignore_errors=True)


def start_encoder(rate, output):
    return subprocess.Popen([
        "ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-c:v", "png", "-framerate", str(rate), "-i", "-", "-vf",
        "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv",
        "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-profile:v", "high", str(output),
    ], stdin=subprocess.PIPE)


def main():
    if len(sys.argv) not in (6, 8):
        sys.exit(__doc__)
    page, output = Path(sys.argv[1]), Path(sys.argv[5])
    rate, start, end = (float(value) for value in sys.argv[2:5])
    width, height = (int(value) for value in sys.argv[6:8]) if len(sys.argv) == 8 else (1080, 1920)
    if not page.is_file():
        sys.exit(f"No such page: {page}")
    encoder = None
    if output.suffix == ".mov":
        encoder = start_encoder(rate, output)
    else:
        output.mkdir(parents=True, exist_ok=True)

    browser = Browser(width, height)
    frame = 0
    try:
        browser.open(page)
        while (time := start + frame / rate) < end:
            browser.run(f"void render({time})")
            picture = browser.picture()
            if encoder:
                encoder.stdin.write(picture)
            else:
                (output / f"{time:05.2f}.png").write_bytes(picture)
            frame += 1
    finally:
        browser.close()
        if encoder:
            encoder.stdin.close()
            encoder.wait()
    if encoder and encoder.returncode:
        sys.exit("ffmpeg failed")
    print(f"{frame} frames")


if __name__ == "__main__":
    main()
