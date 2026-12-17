import Foundation; import Vision; import AppKit
for p in CommandLine.arguments.dropFirst() {
  guard let im=NSImage(contentsOfFile:p), let cg=im.cgImage(forProposedRect:nil,context:nil,hints:nil) else {print("FAIL\t\(p)");continue}
  let r=VNRecognizeTextRequest(); r.recognitionLevel = .accurate; r.usesLanguageCorrection=false; r.recognitionLanguages=["en-US"]
  try? VNImageRequestHandler(cgImage:cg,options:[:]).perform([r])
  print("FILE\t\(p)\t\(cg.width)x\(cg.height)")
  for o in r.results ?? [] { let t=o.topCandidates(1)[0]; let b=o.boundingBox
    print(String(format:"%.4f\t%.4f\t%.4f\t%.4f\t%.2f\t",b.minX,1-b.maxY,b.width,b.height,t.confidence)+t.string)}
}
