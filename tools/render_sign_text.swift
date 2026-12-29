import AppKit
import CoreGraphics
import Foundation

// Usage: render_sign_text <out.png> <width> <height> <text> <bgHex> <fgHex> <borderHex> <vertical:0|1> <fontStyle:sans|serif>
let args = CommandLine.arguments
guard args.count >= 10 else {
    fputs("Usage: render_sign_text out.png w h text bg fg border vertical fontStyle\n", stderr)
    exit(1)
}

let outPath = args[1]
let width = Int(args[2]) ?? 512
let height = Int(args[3]) ?? 160
let text = args[4]
let bgHex = args[5]
let fgHex = args[6]
let borderHex = args[7]
let isVertical = (args[8] == "1")
let fontStyle = args[9]

func parseHex(_ hex: String) -> NSColor {
    let h = hex.trimmingCharacters(in: CharacterSet(charactersIn: "#"))
    var val: UInt64 = 0
    Scanner(string: h).scanHexInt64(&val)
    let r = CGFloat((val >> 16) & 0xFF) / 255.0
    let g = CGFloat((val >> 8) & 0xFF) / 255.0
    let b = CGFloat(val & 0xFF) / 255.0
    return NSColor(srgbRed: r, green: g, blue: b, alpha: 1.0)
}

let bgCol = parseHex(bgHex)
let fgCol = parseHex(fgHex)
let borderCol = parseHex(borderHex)

guard let rep = NSBitmapImageRep(
    bitmapDataPlanes: nil,
    pixelsWide: width,
    pixelsHigh: height,
    bitsPerSample: 8,
    samplesPerPixel: 4,
    hasAlpha: true,
    isPlanar: false,
    colorSpaceName: .calibratedRGB,
    bytesPerRow: 0,
    bitsPerPixel: 0
) else {
    fputs("Failed to create bitmap\n", stderr)
    exit(1)
}

NSGraphicsContext.saveGraphicsState()
let ctx = NSGraphicsContext(bitmapImageRep: rep)!
NSGraphicsContext.current = ctx
let cg = ctx.cgContext
cg.setAllowsAntialiasing(true)
cg.setShouldAntialias(true)

let rect = CGRect(x: 0, y: 0, width: width, height: height)
bgCol.setFill()
cg.fill(rect)

// Outer border frame
let pad = max(4.0, CGFloat(min(width, height)) * 0.055)
let insetRect = rect.insetBy(dx: pad, dy: pad)
let radius = CGFloat(min(width, height)) * 0.09
let borderPath = NSBezierPath(roundedRect: insetRect, xRadius: radius, yRadius: radius)
borderPath.lineWidth = max(3.0, CGFloat(min(width, height)) * 0.042)
borderCol.setStroke()
borderPath.stroke()

// Subtle decorative dots on horizontal plaques
if !isVertical && width > height * 2 {
    let dotR = CGFloat(height) * 0.055
    borderCol.setFill()
    for cx in [pad * 2.3, CGFloat(width) - pad * 2.3] {
        let dr = CGRect(x: cx - dotR, y: CGFloat(height) * 0.5 - dotR, width: dotR * 2, height: dotR * 2)
        cg.fillEllipse(in: dr)
    }
}

func pickFont(_ size: CGFloat) -> NSFont {
    let candidates: [String] = fontStyle == "serif"
        ? ["Songti SC Bold", "STSongti-SC-Bold", "Hiragino Mincho ProN W6", "PingFang SC Semibold", "Hiragino Sans GB W6"]
        : ["PingFang SC Semibold", "Hiragino Sans GB W6", "STHeitiSC-Medium", "PingFang SC Medium"]
    for name in candidates {
        if let f = NSFont(name: name, size: size) {
            return f
        }
    }
    return NSFont.boldSystemFont(ofSize: size)
}

if isVertical {
    let chars = Array(text)
    let n = max(1, chars.count)
    let availH = CGFloat(height) - pad * 3.0
    let cellH = availH / CGFloat(n)
    let fontSize = min(CGFloat(width) * 0.64, cellH * 0.84)
    let font = pickFont(fontSize)
    let attrs: [NSAttributedString.Key: Any] = [.font: font, .foregroundColor: fgCol]
    for (i, ch) in chars.enumerated() {
        let s = String(ch) as NSString
        let sz = s.size(withAttributes: attrs)
        // CoreGraphics/NSView default origin is bottom-left; top char has highest y!
        let cellCenterY = CGFloat(height) - pad * 1.5 - cellH * (CGFloat(i) + 0.5)
        let x = (CGFloat(width) - sz.width) * 0.5
        let y = cellCenterY - sz.height * 0.48
        s.draw(at: NSPoint(x: x, y: y), withAttributes: attrs)
    }
} else {
    let chars = Array(text)
    let n = max(1, chars.count)
    let availW = CGFloat(width) - pad * (width > height * 2 ? 6.0 : 3.2)
    let fontSize = min(CGFloat(height) * 0.58, (availW / CGFloat(n)) * 0.86)
    let font = pickFont(fontSize)
    let kern = n <= 3 ? fontSize * 0.22 : fontSize * 0.08
    let attrs: [NSAttributedString.Key: Any] = [.font: font, .foregroundColor: fgCol, .kern: kern]
    let ns = text as NSString
    let sz = ns.size(withAttributes: attrs)
    let x = (CGFloat(width) - sz.width) * 0.5 + kern * 0.35
    let y = (CGFloat(height) - sz.height) * 0.48
    ns.draw(at: NSPoint(x: x, y: y), withAttributes: attrs)
}

NSGraphicsContext.restoreGraphicsState()

guard let pngData = rep.representation(using: .png, properties: [:]) else {
    fputs("Failed to encode PNG\n", stderr)
    exit(1)
}
try pngData.write(to: URL(fileURLWithPath: outPath))
