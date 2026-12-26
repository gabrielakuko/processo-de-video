// Recorta a pessoa de um quadro (PNG) e grava PNG com fundo transparente. Roda local, sem enviar a imagem para fora.
// Uso: swiftc -O recortar-pessoa.swift -o recortar && ./recortar quadro.png recorte.png
// Requer macOS 14 ou mais novo (Vision, VNGenerateForegroundInstanceMaskRequest).
import Vision
import CoreImage
import AppKit
let a = CommandLine.arguments
let url = URL(fileURLWithPath: a[1])
guard let ci = CIImage(contentsOf: url) else { fatalError("sem imagem") }
let h = VNImageRequestHandler(ciImage: ci)
let req = VNGenerateForegroundInstanceMaskRequest()
try h.perform([req])
guard let r = req.results?.first else { fatalError("sem mascara") }
let buf = try r.generateMaskedImage(ofInstances: r.allInstances, from: h, croppedToInstancesExtent: false)
let out = CIImage(cvPixelBuffer: buf)
let ctx = CIContext()
try ctx.writePNGRepresentation(of: out, to: URL(fileURLWithPath: a[2]), format: CIFormat.RGBA8, colorSpace: CGColorSpace(name: CGColorSpace.sRGB)!)
print("ok")
