# Video tools

The `short-video` skill runs these for you. They also work on their own. Run the commands from the repository's root.

## Build the starter video

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
cp -R skills/short-video/assets/starter work-page
skills/short-video/scripts/build.sh work-page/video.html work-page/cues.json work out.mp4 .venv/bin/python
```

This makes a 6 second video, `out.mp4`, and a sheet of 40 of its frames, `work/sheet.png`.

## How a video is made

A web page defines `render(seconds)`, which draws that exact moment. `render.swift` calls it for each frame, photographs the page and passes the picture to ffmpeg. Nothing plays in real time, so a slow computer gives the same video as a fast one.

Everything on the page must come from the time alone. CSS animations, transitions and timers will not render correctly.

## Scripts

| Script | Use |
|---|---|
| `build.sh <page> <cues.json> <work> <output.mp4> [python [width height]]` | Makes the tune, renders in two halves, joins them and checks the result |
| `render.swift` | `render <page> <fps> <start> <end> <output.mov or folder> [width height]`. With a folder it saves single PNG frames |
| `tune.py <cues.json> <output.wav>` | Makes an original tune with sound effects |
| `check.sh <video> <sheet.png>` | Prints size, length, loudness and black frames, and makes the sheet |
| `record-window.sh <app name> <folder>` | Saves a sharp picture of an app's window each time it changes. `touch <folder>/stop` ends it |
| `instagram-top-reels.js` | Run in a page like `instagram.com/<account>/reels/`. Returns followers and the most viewed reels it can see |
| `frame-sheet.js` | Run in a page with a video. Draws ten moments of it on one sheet, over the page |

Check a few frames before a full render:

```bash
mkdir -p stills
swiftc -O skills/short-video/scripts/render.swift -o work/render
work/render work-page/video.html 1 2 2.5 stills
```

## The cues file

```json
{
  "duration": 26,
  "bpm": 112.5,
  "keys": [0.5, 1.5],
  "clicks": [7.3],
  "chimes": [10.6],
  "muffle": [[13.4, 15.7]]
}
```

All times are in seconds, and only `duration` is required. `keys` and `clicks` add a tap, `chimes` a short rising sound, and `muffle` dulls the music between two times. For a different tune, change `bpm` or add `chords`: four lists of five MIDI notes, lowest first. The third chord ends the tune.

## Scene helpers

`assets/starter/kit.js` has:

| Helper | Use |
|---|---|
| `makeCaption(id, words)`, `drawCaption(id, time, starts, leaves)` | A caption that appears word by word. `"/"` starts a new line and `"*word"` uses the accent colour |
| `makeShots(id, names, width, height)`, `drawShots(time, steps)` | Pictures from `shots/`, one showing at a time |
| `camera(time, stops)`, `placeShot(id, view)` | Moves and zooms over a picture. A view is `[x, y, width]` in the picture's own points |
| `drawCursor(point, placed, press)` | A large pointer whose tip sits on a point of the picture |
| `ease`, `move`, `mix`, `show` | Timing, blending and fading |

Colours, fonts and sizes are at the top of `video.html`. Write your scenes in `scenes.js`.
