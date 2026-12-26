"""Prints the facts to verify and makes a sheet of 40 frames to look at.

Usage: check.py <video.mp4> <sheet.png>
"""
import re
import subprocess
import sys

if len(sys.argv) != 3:
    sys.exit(__doc__)
video, sheet = sys.argv[1:]


def output(*command):
    done = subprocess.run(command, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if done.returncode:
        sys.exit(done.stderr)
    return done


print(output(
    "ffprobe", "-v", "error", "-show_entries",
    "stream=codec_name,width,height,nb_frames,color_space:format=duration,size", "-of", "compact", video).stdout, end="")
levels = output(
    "ffmpeg", "-hide_banner", "-i", video, "-vf", "blackdetect=d=0.05:pix_th=0.02", "-af", "ebur128=peak=true",
    "-f", "null", "-").stderr
for line in levels.splitlines():
    if re.search(r"black_start|^ +(I|Peak):", line):
        print(line)
duration = float(output("ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", video).stdout)
output("ffmpeg", "-y", "-v", "error", "-i", video, "-vf", f"fps={40 / duration},scale=300:-1,tile=8x5", "-frames:v", "1", sheet)
print(f"Sheet: {sheet}")
