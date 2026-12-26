#!/bin/bash
# Usage: record-window.sh <app name as macOS shows it> <folder>
# Saves a full resolution picture each time the window changes, until <folder>/stop exists. macOS only.
set -euo pipefail
app=$1 folder=$2 last=""
mkdir -p "$folder"; rm -f "$folder/stop"
id=$(APP="$app" swift - <<'SWIFT'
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
SWIFT
)
[ -n "$id" ] || { echo "No window found for $app" >&2; exit 1; }
echo "Recording window $id"
while [ ! -f "$folder/stop" ]; do
  file="$folder/$(python3 -c 'import time; print("%.2f" % time.time())').png"
  screencapture -x -o -l "$id" "$file"
  hash=$(md5 -q "$file")
  if [ "$hash" = "$last" ]; then rm "$file"; fi
  last=$hash
  sleep 0.05
done
