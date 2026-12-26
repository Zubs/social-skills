"""Builds a short video, a still image and, on Windows and Linux, a window recording. Run: python tests/smoke.py"""
import json
import subprocess
import sys
import tempfile
import time
from pathlib import Path

skill = Path(__file__).resolve().parent.parent / "skills" / "short-video"
starter = skill / "assets" / "starter"
WINDOW = """
import tkinter
window = tkinter.Tk()
window.title("Smoke test window")
window.geometry("400x300")
window.configure(background="#ff0000")
window.after(4000, lambda: window.configure(background="#0000ff"))
window.mainloop()
"""


def script(name, *values):
    return [sys.executable, str(skill / "scripts" / name), *map(str, values)]


def size(file):
    return subprocess.run([
        "ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=width,height", "-of", "csv=p=0", str(file),
    ], check=True, capture_output=True, text=True).stdout.strip()


def colour(file):
    """The middle pixel, as red, green and blue."""
    return tuple(subprocess.run([
        "ffmpeg", "-v", "error", "-i", str(file), "-vf", "crop=1:1", "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-",
    ], check=True, capture_output=True).stdout)


def record(work):
    folder = work / "window shots"
    window = subprocess.Popen([sys.executable, "-c", WINDOW])
    try:
        time.sleep(2)
        recorder = subprocess.Popen(script("record-window.py", "smoke test", folder))
        time.sleep(6)
        (folder / "stop").touch()
        assert recorder.wait(20) == 0, "the recorder failed"
    finally:
        window.kill()
    colours = [colour(file) for file in sorted(folder.glob("*.png"))]
    assert colours[0] == (255, 0, 0) and colours[-1] == (0, 0, 255), colours


with tempfile.TemporaryDirectory() as name:
    # A space and an accent catch most path mistakes.
    work = Path(name) / "wörk folder"
    work.mkdir()
    cues = work / "cues.json"
    cues.write_text(json.dumps({"duration": 2, "keys": [0.5]}), encoding="utf-8")
    subprocess.run(script("build.py", starter / "video.html", cues, work / "build", work / "out.mp4", 540, 960), check=True)
    assert size(work / "out.mp4") == "540,960"
    assert (work / "build" / "sheet.png").is_file()

    page = work / "still.html"
    page.write_text("<body style='background:#0f0'><script>function render() {}</script>", encoding="utf-8")
    subprocess.run(script("render.py", page, 1, 0, 1, work / "stills", 1080, 1350), check=True)
    assert size(work / "stills" / "00.00.png") == "1080,1350"
    assert colour(work / "stills" / "00.00.png") == (0, 255, 0)

    # macOS needs a person to allow screen recording.
    if sys.platform != "darwin":
        record(work)
print("All good")
