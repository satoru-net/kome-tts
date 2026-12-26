import Foundation

/// Compares this device's readings with the ones made on the Mac (want.txt: text, kana, reading), and times the voice.
enum Check {
    /// Every sentence without and with the kanji-numeral rule -> Documents/both.tsv, going on from where the last run stopped.
    static func both(_ m: Mini, folder: URL) {
        guard let t = try? String(contentsOf: folder.appendingPathComponent("want.txt"), encoding: .utf8),
              let w = try? String(contentsOf: folder.appendingPathComponent("wide.txt"), encoding: .utf8) else { return }
        let all = t.split(separator: "\n").map { String($0.split(separator: "\t")[0]) } + w.split(separator: "\n").map(String.init)
        let file = URL.documentsDirectory.appendingPathComponent("both.tsv")
        if !FileManager.default.fileExists(atPath: file.path) { try? Data().write(to: file) }
        var at = ((try? String(contentsOf: file, encoding: .utf8)) ?? "").split(separator: "\n").count
        guard let h = try? FileHandle(forWritingTo: file) else { return }
        _ = try? h.seekToEnd()
        while at < all.count {
            var out = ""
            for s in all[at..<min(at + 100, all.count)] {
                Mini.kanji = false
                let a = m.words(s).words.map { $0.k }.joined()
                Mini.kanji = true
                out += s + "\t" + a + "\t" + m.words(s).words.map { $0.k }.joined() + "\n"
            }
            try? h.write(contentsOf: Data(out.utf8))
            at += 100
            log("both \(at)")
        }
        log("both written")
    }
    static func log(_ s: String) { FileHandle.standardError.write(Data((s + "\n").utf8)) }
    static func run(_ m: Mini, want: URL) -> String {
        guard let t = try? String(contentsOf: want, encoding: .utf8) else { return "no want.txt" }
        var n = 0, kana = 0, accent = 0, bad: [String] = []
        let start = Date()
        for l in t.split(separator: "\n") {
            let p = l.split(separator: "\t", omittingEmptySubsequences: false).map(String.init)
            if p.count != 3 { continue }
            n += 1
            if n == 1 || n % 200 == 0 { log(String(format: "%d at %.2f s", n, Date().timeIntervalSince(start))) }
            let k = m.words(p[0]).words.map { $0.k }.joined(), r = m.reading(p[0])
            if k == p[1] { kana += 1 }
            if r == p[2] { accent += 1 }
            if k != p[1] || r != p[2] { bad.append(p[0] + "\n  Mac  " + p[2] + "\n  here " + r + (k == p[1] ? "" : "\n  kana " + p[1] + " / " + k)) }
        }
        let read = Date().timeIntervalSince(start)
        var sound = 0.0, took = 0.0, first = 0.0
        for (i, s) in t.split(separator: "\n").suffix(15).enumerated() {
            let b = Date(), a = m.say(String(s.split(separator: "\t")[0]))
            let e = Date().timeIntervalSince(b)
            if i == 0 { first = e }
            took += e; sound += Double(a.count) / 24000
        }
        return """
        sentences \(n)
        same kana \(kana)
        same reading with accents \(accent)
        reading \(String(format: "%.2f", read / Double(max(n, 1)) * 500)) ms a sentence
        voice \(String(format: "%.1f", sound)) s of sound in \(String(format: "%.3f", took)) s = \(String(format: "%.0f", sound / max(took, 1e-6))) times real time, first sentence \(String(format: "%.0f", first * 1000)) ms

        """ + bad.prefix(60).joined(separator: "\n")
    }
}
