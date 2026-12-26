import Foundation
// usage: sample DATA-FOLDER OUT-FOLDER ; stdin: one line a file, several sentences allowed -> 01.wav, 02.wav ...
let a = CommandLine.arguments
guard let m = Mini(folder: URL(fileURLWithPath: a[1])) else { print("cannot open"); exit(1) }
var n = 0
while let line = readLine() {
    n += 1
    var s: [Float] = []
    for t in Mini.sentences(line) {
        print(n, m.reading(t))
        if !s.isEmpty { s += [Float](repeating: 0, count: 4800) }
        s += m.say(t)
    }
    let pcm = s.map { Int16(max(-1, min(1, $0)) * 32767) }
    var d = Data()
    func u32(_ v: Int) { withUnsafeBytes(of: UInt32(v).littleEndian) { d.append(contentsOf: $0) } }
    func u16(_ v: Int) { withUnsafeBytes(of: UInt16(v).littleEndian) { d.append(contentsOf: $0) } }
    d.append(Data("RIFF".utf8)); u32(36 + pcm.count * 2); d.append(Data("WAVEfmt ".utf8)); u32(16); u16(1); u16(1); u32(24000); u32(48000); u16(2); u16(16)
    d.append(Data("data".utf8)); u32(pcm.count * 2); pcm.withUnsafeBytes { d.append(contentsOf: $0) }
    try! d.write(to: URL(fileURLWithPath: a[2] + String(format: "/%02d.wav", n)))
    print(n, String(format: "%.1f s", Double(s.count) / 24000))
}
