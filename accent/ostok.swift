import Foundation
// each line of stdin -> its words as surface<US>katakana, joined by <RS>; the system's Japanese tokenizer reads them
setvbuf(stdout, nil, _IOFBF, 1<<16)
let loc = Locale(identifier:"ja") as CFLocale
func needs(_ w:String)->Bool { for u in w.unicodeScalars { let v=u.value
  if (0x4E00...0x9FFF).contains(v)||v==0x3005||v==0x3006||v==0x30F6||(0x30...0x39).contains(v)||(0x41...0x5A).contains(v)||(0x61...0x7A).contains(v) {return true} }; return false }
func kata(_ w:String)->String { var s=String.UnicodeScalarView(); for u in w.unicodeScalars { s.append((0x3041...0x3096).contains(u.value) ? UnicodeScalar(u.value+0x60)! : u) }; return String(s) }
while let line = readLine() { autoreleasepool {
  let ns = line as NSString; var out:[String]=[]
  let t = CFStringTokenizerCreate(nil, line as CFString, CFRangeMake(0, ns.length), kCFStringTokenizerUnitWordBoundary, loc)!
  var end = 0
  while CFStringTokenizerAdvanceToNextToken(t) != [] {
    let r = CFStringTokenizerGetCurrentTokenRange(t)
    if r.location > end { out.append(ns.substring(with:NSRange(location:end,length:r.location-end))+"\u{1f}") }
    end = r.location+r.length
    let w = ns.substring(with: NSRange(location:r.location,length:r.length)); var k = w
    if w=="は" {k="ワ"} else if w=="へ" {k="エ"} else if !needs(w) {k=kata(w)}
    else if let l = CFStringTokenizerCopyCurrentTokenAttribute(t, kCFStringTokenizerAttributeLatinTranscription) as? String { k = l.applyingTransform(.latinToKatakana, reverse:false) ?? "" }
    out.append(w+"\u{1f}"+k)
  }
  if end < ns.length { out.append(ns.substring(from:end)+"\u{1f}") }
  print(out.joined(separator:"\u{1e}"))
} }
