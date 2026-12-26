# Making the video

The page draws any moment from the time alone (`render(seconds)`), a headless browser photographs each frame, and ffmpeg encodes them. So every render is identical, frames can be checked early, and sound lines up exactly.

## Before you start

In the commands below, `<python>` is a Python that has the packages, and `scripts/` is in this skill's folder. If the packages are missing, make a virtual environment in the work folder, after asking:

```text
python -m venv <work>/venv
<python> -m pip install numpy soundfile websocket-client
```

`<python>` is then `<work>/venv/bin/python`, or `<work>\venv\Scripts\python.exe` on Windows. The first command may be `python3` on macOS and Linux, or `py` on Windows. The renderer finds Chrome, Edge or Chromium by itself; set `BROWSER_PATH` if it does not.

## 1. Plan the scenes

Write the timeline first: when each scene starts, and when each key, click and change happens. Whole bars of music help. At 112.5 beats a minute, one scene of three bars is 6.4 seconds. The same times go in `scenes.js` and `cues.json`.

Captions are short, one or two lines, in plain words, appearing word by word near the action they describe. Follow the brand's own writing rules if it has any.

## 2. Capture the real product

1. Look for a demo mode or seed data in the project. Never record the user's real data or accounts. If you must move their app data aside, copy it first, compare the copy, and put it back at the end.
2. Run `<python> scripts/record-window.py "<window>" <folder>` in the background. `<window>` is the app's name on macOS, and part of the window's title on Windows and Linux. It saves a sharp picture each time the window changes and leaves out the mouse pointer. macOS may ask the user to allow screen recording. Linux needs X11 and `xdotool`, and the window must stay uncovered; on Wayland, use the desktop's own screenshot tool. For a website, browser screenshots at twice the size do the same job.
3. Do each step slowly, about a second apart, because it saves two or three pictures a second. Creating a file called `stop` in the folder ends it.
4. Use the real result of a real action. Shortening waits is fine; say so. Do not fake an outcome.
5. Look at every picture you keep for names, emails, keys, other apps and notifications.

## 3. Build the scenes

Copy `assets/starter/` into the project and set colours and fonts from the brand's tokens. Put captures in `shots/`. `kit.js` has captions, captures, camera moves and a large pointer; `scenes.js` is the example to replace.

- Widescreen apps do not fit a vertical frame, so zoom to the part being used and move the camera with the action. On a high density screen, captures are twice the size in points, so a zoom of up to 2x stays sharp. On an ordinary screen they are not, so make the window large and zoom less.
- Aim the pointer at real button positions, beside text and not over it.
- Everything comes from `time`. Timers, CSS animations and transitions will not render correctly.

## 4. Check stills before rendering

```text
<python> scripts/render.py <page.html> 1 <time> <time + 0.5> <folder>
```

Check the first frame, the middle of each scene and each change. Fix these before the full render.

## 5. Sound

`scripts/tune.py` makes an original tune with key, click and chime sounds from `cues.json`, so there is no licence to clear. Never use a song without a licence that covers this use.

For a voice, use a free text to speech model whose licence allows commercial use (Kokoro is one). Check the licence and ask before installing. Offer it as a second version beside the tune.

## 6. Render

```text
<python> scripts/build.py <page.html> <cues.json> <work> <output.mp4> [width height]
```

It renders two halves at once, adds the sound and runs `check.py`. A 26 second video takes a minute or two on a laptop, so run it in the background and follow the project's rules on heavy work. About -14 to -18 LUFS is a sensible loudness.
