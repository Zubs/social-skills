"""Makes the tune, renders the page in two halves at once, joins them and checks the result.

Usage: build.py <page.html> <cues.json> <work folder> <output.mp4> [width height]
"""
import json
import subprocess
import sys
from pathlib import Path

if len(sys.argv) not in (5, 7):
    sys.exit(__doc__)
here = Path(__file__).resolve().parent
page, cues, work, output = (Path(value) for value in sys.argv[1:5])
size = sys.argv[5:7]
work.mkdir(parents=True, exist_ok=True)
output.parent.mkdir(parents=True, exist_ok=True)
duration = json.loads(cues.read_text(encoding="utf-8"))["duration"]
half = round(duration * 15) / 30


def script(name, *values):
    return [sys.executable, str(here / name), *map(str, values)]


subprocess.run(script("tune.py", cues, work / "tune.wav"), check=True)
halves = [
    subprocess.Popen(script("render.py", page, 30, start, end, work / name, *size))
    for start, end, name in ((0, half, "part-1.mov"), (half, duration, "part-2.mov"))
]
if any([part.wait() for part in halves]):
    sys.exit("Rendering failed")
(work / "parts.txt").write_text("file 'part-1.mov'\nfile 'part-2.mov'\n", encoding="utf-8")
subprocess.run([
    "ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(work / "parts.txt"),
    "-i", str(work / "tune.wav"), "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
    "-movflags", "+faststart", "-t", str(duration), str(output),
], check=True)
subprocess.run(script("check.py", output, work / "sheet.png"), check=True)
