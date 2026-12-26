"""Saves a full resolution picture each time a window changes, until a file called "stop" exists in the folder.

Usage: record-window.py <app name, or part of the window's title> <folder>
macOS: use the app's name as macOS shows it. Needs Xcode's command line tools.
Windows: use part of the window's title. Needs ffmpeg.
Linux: use part of the window's title. Needs X11, xdotool and ffmpeg. Keep the window uncovered.
"""
import hashlib
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

MAC_WINDOW = """
import CoreGraphics
import Foundation
let name = ProcessInfo.processInfo.environment["APP"]!
let windows = CGWindowListCopyWindowInfo([.optionAll, .excludeDesktopElements], kCGNullWindowID) as! [[String: Any]]
let found = windows.filter { $0["kCGWindowOwnerName"] as? String == name && $0["kCGWindowLayer"] as? Int == 0 }
func area(_ window: [String: Any]) -> Double {
  let bounds = window["kCGWindowBounds"] as! [String: Double]
  return bounds["Width"]! * bounds["Height"]!
}
if let largest = found.max(by: { area($0) < area($1) }) { print(largest["kCGWindowNumber"]!) }
"""


def run(*command, **options):
    return subprocess.run(command, check=True, capture_output=True, **options).stdout


def mac(name):
    window = run("swift", "-", input=MAC_WINDOW.encode(), env={**os.environ, "APP": name}).decode().strip()

    def save(file):
        run("screencapture", "-x", "-o", "-l", window, str(file))
    return window, save


def linux(name):
    if not os.environ.get("DISPLAY") or not shutil.which("xdotool"):
        sys.exit("Recording a window on Linux needs X11 and xdotool. On Wayland, use your desktop's own screenshot tool.")
    found = subprocess.run(["xdotool", "search", "--onlyvisible", "--name", name], capture_output=True, text=True).stdout.split()

    def area(window):
        shape = dict(line.split("=") for line in run("xdotool", "getwindowgeometry", "--shell", window).decode().split())
        return int(shape["WIDTH"]) * int(shape["HEIGHT"])
    window = max(found, key=area, default="")

    def save(file):
        run("ffmpeg", "-y", "-loglevel", "error", "-f", "x11grab", "-draw_mouse", "0", "-window_id", window,
            "-i", os.environ["DISPLAY"], "-frames:v", "1", str(file))
    return window, save


def windows(name):
    import ctypes
    from ctypes import wintypes

    user, gdi = ctypes.WinDLL("user32"), ctypes.WinDLL("gdi32")
    handle, number = wintypes.HANDLE, ctypes.c_int
    # Without these, 64-bit handles are cut to 32 bits.
    for call, result, values in (
        (user.IsWindowVisible, wintypes.BOOL, [handle]),
        (user.GetWindowTextW, number, [handle, wintypes.LPWSTR, number]),
        (user.GetWindowRect, wintypes.BOOL, [handle, ctypes.POINTER(wintypes.RECT)]),
        (user.GetDC, handle, [handle]),
        (user.ReleaseDC, number, [handle, handle]),
        (user.PrintWindow, wintypes.BOOL, [handle, handle, wintypes.UINT]),
        (gdi.CreateCompatibleDC, handle, [handle]),
        (gdi.CreateCompatibleBitmap, handle, [handle, number, number]),
        (gdi.SelectObject, handle, [handle, handle]),
        (gdi.GetDIBits, number, [handle, handle, wintypes.UINT, wintypes.UINT, ctypes.c_void_p, ctypes.c_void_p, wintypes.UINT]),
        (gdi.DeleteObject, wintypes.BOOL, [handle]),
        (gdi.DeleteDC, wintypes.BOOL, [handle]),
    ):
        call.restype, call.argtypes = result, values
    user.SetProcessDPIAware()  # Real pixels, not scaled ones.

    def size(window):
        box = wintypes.RECT()
        user.GetWindowRect(window, ctypes.byref(box))
        return box.right - box.left, box.bottom - box.top

    found = []

    @ctypes.WINFUNCTYPE(wintypes.BOOL, handle, wintypes.LPARAM)
    def look(window, _):
        title = ctypes.create_unicode_buffer(512)
        user.GetWindowTextW(window, title, 512)
        if user.IsWindowVisible(window) and name.lower() in title.value.lower():
            found.append(window)
        return True
    user.EnumWindows(look, 0)
    window = max(found, key=lambda each: size(each)[0] * size(each)[1], default=None)

    def save(file):
        width, height = size(window)
        # A BITMAPINFOHEADER: 40 bytes, a negative height for top-down rows, one plane, 32 bits.
        header = (ctypes.c_int32 * 10)(40, width, -height, 1 | 32 << 16)
        pixels = ctypes.create_string_buffer(width * height * 4)
        screen = user.GetDC(None)
        memory = gdi.CreateCompatibleDC(screen)
        bitmap = gdi.CreateCompatibleBitmap(screen, width, height)
        before = gdi.SelectObject(memory, bitmap)
        # 2 is PW_RENDERFULLCONTENT, which includes content drawn by the graphics card.
        drawn = user.PrintWindow(window, memory, 2)
        gdi.SelectObject(memory, before)
        rows = gdi.GetDIBits(memory, bitmap, 0, height, pixels, header, 0)
        gdi.DeleteObject(bitmap)
        gdi.DeleteDC(memory)
        user.ReleaseDC(None, screen)
        if not drawn or not rows:
            sys.exit("Windows could not photograph the window. Is it closed or minimised?")
        run("ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr0", "-s", f"{width}x{height}",
            "-i", "-", "-frames:v", "1", "-pix_fmt", "rgb24", str(file), input=pixels.raw)
    return window, save


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    name, folder = sys.argv[1], Path(sys.argv[2])
    find = {"darwin": mac, "win32": windows}.get(sys.platform, linux)
    window, save = find(name)
    if not window:
        sys.exit(f"No window found for {name}")
    folder.mkdir(parents=True, exist_ok=True)
    stop = folder / "stop"
    if stop.exists():
        stop.unlink()
    print(f"Recording window {window}", flush=True)
    last = None
    while not stop.exists():
        file = folder / f"{time.time():.2f}.png"
        save(file)
        picture = hashlib.md5(file.read_bytes()).digest()
        if picture == last:
            file.unlink()
        last = picture
        time.sleep(0.05)


if __name__ == "__main__":
    main()
