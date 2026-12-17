import Foundation; import Vision; import AppKit
setvbuf(stdout,nil,_IOLBF,0)
for p in CommandLine.arguments.dropFirst() { autoreleasepool {
  guard let im=NSImage(contentsOfFile:p), let cg=im.cgImage(forProposedRect:nil,context:nil,hints:nil) else {print("FAIL\t\(p)");return}
  let w=1000, h=cg.height*1000/cg.width
  let c=CGContext(data:nil,width:w,height:h,bitsPerComponent:8,bytesPerRow:0,space:CGColorSpaceCreateDeviceRGB(),bitmapInfo:CGImageAlphaInfo.noneSkipLast.rawValue)!
  c.interpolationQuality = .high; c.setFillColor(CGColor(red:1,green:1,blue:1,alpha:1)); c.fill(CGRect(x:0,y:0,width:w,height:h)); c.draw(cg,in:CGRect(x:0,y:0,width:w,height:h))
  let r=VNRecognizeTextRequest(); r.recognitionLevel = .accurate; r.usesLanguageCorrection=false; r.recognitionLanguages=["en-US"]
  try? VNImageRequestHandler(cgImage:c.makeImage()!,options:[:]).perform([r])
  var s="FILE\t\(p)\t\(cg.width)x\(cg.height)\n"
  for o in r.results ?? [] { let t=o.topCandidates(1)[0]; let b=o.boundingBox
    s+=String(format:"%.4f\t%.4f\t%.4f\t%.4f\t%.2f\t",b.minX,1-b.maxY,b.width,b.height,t.confidence)+t.string+"\n"}
  try! s.write(toFile:"ocrout/"+(p as NSString).lastPathComponent+".tsv",atomically:true,encoding:.utf8)
}}
