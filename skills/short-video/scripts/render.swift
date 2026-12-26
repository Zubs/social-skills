import AppKit
import WebKit

// Usage: render <page.html> <frames per second> <start> <end> <output.mov, or a folder for single frames> [width height]
// The page defines render(seconds) and draws that exact moment. For a still image, use a folder with 1 0 1.
let arguments = CommandLine.arguments
let page = URL(fileURLWithPath: arguments[1])
let framesPerSecond = Double(arguments[2])!
let start = Double(arguments[3])!
let end = Double(arguments[4])!
let output = arguments[5]
let width = arguments.count > 7 ? Int(arguments[6])! : 1080
let height = arguments.count > 7 ? Int(arguments[7])! : 1920
let size = NSSize(width: width, height: height)
let savesFrames = !output.hasSuffix(".mov")

final class Renderer: NSObject, WKNavigationDelegate {
  let view = WKWebView(frame: NSRect(origin: .zero, size: size))
  let window = NSWindow(
    contentRect: NSRect(origin: NSPoint(x: -5000, y: -5000), size: size),
    styleMask: .borderless, backing: .buffered, defer: false)
  let encoder = Process()
  let pipe = Pipe()
  var frame = 0

  func begin() {
    window.contentView = view
    window.orderBack(nil)
    view.navigationDelegate = self
    if !savesFrames { startEncoder() }
    view.loadFileURL(page, allowingReadAccessTo: page.deletingLastPathComponent())
  }

  func startEncoder() {
    encoder.executableURL = URL(fileURLWithPath: "/usr/bin/env")
    encoder.arguments = [
      "ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", "\(width)x\(height)",
      "-r", "\(Int(framesPerSecond))", "-i", "-", "-vf",
      "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv",
      "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-profile:v", "high", output,
    ]
    encoder.standardInput = pipe
    try! encoder.run()
  }

  func webView(_ webView: WKWebView, didFinish navigation: WKNavigation!) {
    webView.callAsyncJavaScript(
      "await Promise.all([...document.fonts].map((font) => font.load())); await Promise.all([...document.images].map((image) => image.decode())); return 1",
      arguments: [:], in: nil, in: .page
    ) { result in
      if case .failure(let error) = result { fatalError("Loading: \(error)") }
      self.view.takeSnapshot(with: nil) { _, _ in self.next() }
    }
  }

  func next() {
    let time = start + Double(frame) / framesPerSecond
    guard time < end else { return finish() }
    view.evaluateJavaScript("render(\(time))") { _, error in
      if let error { fatalError("\(time): \(error)") }
      let settings = WKSnapshotConfiguration()
      settings.snapshotWidth = NSNumber(value: width)
      self.view.takeSnapshot(with: settings) { image, error in
        guard let image else { fatalError("\(String(describing: error))") }
        autoreleasepool { self.write(image, at: time) }
        self.frame += 1
        self.next()
      }
    }
  }

  func write(_ image: NSImage, at time: Double) {
    let bitmap = NSBitmapImageRep(
      bitmapDataPlanes: nil, pixelsWide: width, pixelsHigh: height, bitsPerSample: 8,
      samplesPerPixel: 4, hasAlpha: true, isPlanar: false, colorSpaceName: .deviceRGB,
      bytesPerRow: width * 4, bitsPerPixel: 32)!
    NSGraphicsContext.current = NSGraphicsContext(bitmapImageRep: bitmap)
    NSGraphicsContext.current!.imageInterpolation = .high
    image.draw(in: NSRect(origin: .zero, size: size))
    if savesFrames {
      let name = String(format: "%05.2f.png", time)
      let file = URL(fileURLWithPath: output).appendingPathComponent(name)
      try! bitmap.representation(using: .png, properties: [:])!.write(to: file)
    } else {
      pipe.fileHandleForWriting.write(Data(bytes: bitmap.bitmapData!, count: width * 4 * height))
    }
  }

  func finish() {
    if !savesFrames {
      pipe.fileHandleForWriting.closeFile()
      encoder.waitUntilExit()
    }
    print("\(frame) frames")
    exit(0)
  }
}

let app = NSApplication.shared
app.setActivationPolicy(.accessory)
let renderer = Renderer()
renderer.begin()
app.run()
