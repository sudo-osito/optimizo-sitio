// recorte-web.swift entrada.png salida(.webp|.png) [ancho_max]
// Recorta el borde transparente, escala al ancho máximo y exporta (WebP con alfa si el sistema lo permite).
import Foundation; import ImageIO; import CoreGraphics; import UniformTypeIdentifiers
let a = CommandLine.arguments
let src = CGImageSourceCreateWithURL(URL(fileURLWithPath: a[1]) as CFURL, nil)!
let img = CGImageSourceCreateImageAtIndex(src, 0, nil)!
let w = img.width, h = img.height
let ctx = CGContext(data: nil, width: w, height: h, bitsPerComponent: 8, bytesPerRow: w*4, space: CGColorSpace(name: CGColorSpace.sRGB)!, bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue)!
ctx.draw(img, in: CGRect(x: 0, y: 0, width: w, height: h))
let p = ctx.data!.bindMemory(to: UInt8.self, capacity: w*h*4)
var x0 = w, y0 = h, x1 = 0, y1 = 0
for y in 0..<h { for x in 0..<w where p[(y*w+x)*4+3] > 8 { x0 = min(x0,x); x1 = max(x1,x); y0 = min(y0,y); y1 = max(y1,y) } }
let pad = 4
let r = CGRect(x: max(0,x0-pad), y: max(0,y0-pad), width: min(w,x1+pad)-max(0,x0-pad), height: min(h,y1+pad)-max(0,y0-pad))
let full = ctx.makeImage()!
let crop = full.cropping(to: r)!   // contexto con origen arriba-izquierda en memoria
let maxW = a.count > 3 ? Int(a[3])! : crop.width
let s = min(1.0, Double(maxW)/Double(crop.width))
let ow = Int(Double(crop.width)*s), oh = Int(Double(crop.height)*s)
let c2 = CGContext(data: nil, width: ow, height: oh, bitsPerComponent: 8, bytesPerRow: ow*4, space: CGColorSpace(name: CGColorSpace.sRGB)!, bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue)!
c2.interpolationQuality = .high
c2.draw(crop, in: CGRect(x: 0, y: 0, width: ow, height: oh))
let out = c2.makeImage()!
let ext = (a[2] as NSString).pathExtension
let type = (ext == "webp" ? "org.webmproject.webp" : ext == "avif" ? "public.avif" : UTType.png.identifier) as CFString
guard let d = CGImageDestinationCreateWithURL(URL(fileURLWithPath: a[2]) as CFURL, type, 1, nil) else { print("formato no soportado"); exit(2) }
CGImageDestinationAddImage(d, out, [kCGImageDestinationLossyCompressionQuality: 0.86] as CFDictionary)
print(CGImageDestinationFinalize(d) ? "ok \(ow)x\(oh)" : "fallo")
