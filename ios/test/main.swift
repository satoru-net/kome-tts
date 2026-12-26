import Foundation
// usage: check DATA-FOLDER want.txt [out.raw]  (the Mac build of the same code)
let a = CommandLine.arguments
guard let m = Mini(folder: URL(fileURLWithPath: a[1])) else { print("cannot open"); exit(1) }
print(Check.run(m, want: URL(fileURLWithPath: a[2])))
if a.count > 3 {
    let s = m.say("一番安い種は、ひまわりの種で260円です。")
    try! s.withUnsafeBytes { Data($0) }.write(to: URL(fileURLWithPath: a[3]))
}
