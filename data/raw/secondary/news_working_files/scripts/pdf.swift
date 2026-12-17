import PDFKit; import AppKit
let d=PDFDocument(url:URL(fileURLWithPath:CommandLine.arguments[1]))!
for i in 0..<d.pageCount { let p=d.page(at:i)!; print("PAGE",i, p.string ?? "")
 let b=p.bounds(for:.mediaBox); let im=p.thumbnail(of:NSSize(width:b.width*3,height:b.height*3),for:.mediaBox)
 try? NSBitmapImageRep(data:im.tiffRepresentation!)!.representation(using:.png,properties:[:])!.write(to:URL(fileURLWithPath:CommandLine.arguments[1]+"_\(i).png")) }
