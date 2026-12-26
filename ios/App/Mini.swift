import Foundation

/// Text -> words with their readings (the system's tokenizer, put right by rules and a small table) -> sound.
/// A port of chain/front.py, chain/numbers_ja.py and accent/feat.py; Tables.swift is written by ios/tables.py.
final class Mini: @unchecked Sendable {
    typealias Word = (w: String, k: String)
    nonisolated(unsafe) static var kanji = true   // off only to compare
    private let engine: OpaquePointer
    private let fix: [String: String]
    private let moraID: [String: UInt16]
    private let locale = Locale(identifier: "ja") as CFLocale

    init?(folder: URL) {
        func table(_ n: String) -> String? {
            guard let d = try? Data(contentsOf: folder.appendingPathComponent(n)), let t = try? (d as NSData).decompressed(using: .lzma) else { return nil }
            return String(data: t as Data, encoding: .utf8)
        }
        guard let f = table("fix.lzma"),
              let e = mini_open(folder.appendingPathComponent("voice.lzma").path, folder.appendingPathComponent("accent.lzma").path) else { return nil }
        engine = e
        var t: [String: String] = [:]
        for l in f.split(separator: "\n") { let p = l.split(separator: "\t"); if p.count == 2 { t[String(p[0])] = String(p[1]) } }
        fix = t
        moraID = Dictionary(uniqueKeysWithValues: Tables.moras.enumerated().map { ($1, UInt16($0)) })
    }

    private static func take(_ p: UnsafeMutablePointer<CChar>?) -> String { guard let p else { return "" }; defer { mini_free(p) }; return String(cString: p) }
    static func sentences(_ t: String) -> [String] { take(mini_sentences(t)).split(separator: "\n").map(String.init) }

    // MARK: words

    private static func needs(_ w: String) -> Bool {
        w.unicodeScalars.contains { let v = $0.value; return (0x4E00...0x9FFF).contains(v) || v == 0x3005 || v == 0x3006 || v == 0x30F6 || (0x30...0x39).contains(v) || (0x41...0x5A).contains(v) || (0x61...0x7A).contains(v) }
    }
    private static func kata(_ w: String) -> String {
        var s = String.UnicodeScalarView()
        for u in w.unicodeScalars { s.append((0x3041...0x3096).contains(u.value) ? UnicodeScalar(u.value + 0x60)! : u) }
        return String(s)
    }
    /// What the system reads, word by word; gaps come with an empty reading.
    func system(_ text: String) -> [Word] {
        let ns = text as NSString
        var out: [Word] = [], end = 0
        let t = CFStringTokenizerCreate(nil, text as CFString, CFRangeMake(0, ns.length), kCFStringTokenizerUnitWordBoundary, locale)!
        while CFStringTokenizerAdvanceToNextToken(t) != [] {
            let r = CFStringTokenizerGetCurrentTokenRange(t)
            if r.location > end { out.append((ns.substring(with: NSRange(location: end, length: r.location - end)), "")) }
            end = r.location + r.length
            let w = ns.substring(with: NSRange(location: r.location, length: r.length))
            var k = w
            if w == "は" { k = "ワ" } else if w == "へ" { k = "エ" } else if !Self.needs(w) { k = Self.kata(w) }
            else if let l = CFStringTokenizerCopyCurrentTokenAttribute(t, kCFStringTokenizerAttributeLatinTranscription) as? String { k = l.applyingTransform(.latinToKatakana, reverse: false) ?? "" }
            out.append((w, k))
        }
        if end < ns.length { out.append((ns.substring(from: end), "")) }
        return out
    }

    private static let capitals = try! NSRegularExpression(pattern: "[A-Za-z]+")
    private static let number = try! NSRegularExpression(pattern: "([0-9]{1,3}(?:,[0-9]{3})+(?![0-9])|[0-9]+)(\\.[0-9]+)?")

    func words(_ sentence: String) -> (text: String, words: [Word]) {
        var t = Self.take(mini_prepare(engine, sentence.replacingOccurrences(of: "\n", with: " ")))
        for m in Self.capitals.matches(in: t, range: NSRange(location: 0, length: (t as NSString).length)).reversed() {
            let s = (t as NSString).substring(with: m.range)
            t = (t as NSString).replacingCharacters(in: m.range, with: s.uppercased().unicodeScalars.map { Tables.letters[Int($0.value) - 65] }.joined())
        }
        if Mini.kanji { t = Numbers.digits(t) }
        let ns = t as NSString
        var ws: [Word] = [], at = 0
        for m in Self.number.matches(in: t, range: NSRange(location: 0, length: ns.length)) where m.range.location >= at {
            let s = m.range.location, e = s + m.range.length
            if s > at { ws += system(ns.substring(with: NSRange(location: at, length: s - at))) }
            let frac = m.range(at: 2).location == NSNotFound ? "" : ns.substring(with: m.range(at: 2))
            let (p, n) = Numbers.read(ns.substring(with: m.range(at: 1)), frac, ns.substring(from: e), ns.substring(to: s).hasSuffix("月"))
            ws += p
            at = e + n
        }
        if at < ns.length { ws += system(ns.substring(from: at)) }
        var out: [Word] = []
        for (i, x) in ws.enumerated() {
            let p = i > 0 ? ws[i - 1].w : "", n = i + 1 < ws.count ? ws[i + 1].w : ""
            let k = fix["\(p)|\(x.w)|"] ?? fix["|\(x.w)|\(n)"] ?? fix["|\(x.w)|"] ?? x.k
            if let l = out.last, l.w == "新", Tables.new.contains(x.w) { out[out.count - 1] = ("新" + x.w, l.k + k) } else { out.append((x.w, k)) }
        }
        return (t, out)
    }

    // MARK: what the accent model sees

    private static let crc: [UInt32] = (0..<256).map { i in (0..<8).reduce(UInt32(i)) { c, _ in c & 1 == 1 ? 0xEDB88320 ^ (c >> 1) : c >> 1 } }
    private static func hash(_ s: String) -> UInt16 { UInt16((s.utf8.reduce(~UInt32(0)) { crc[Int(($0 ^ UInt32($1)) & 255)] ^ ($0 >> 8) } ^ ~UInt32(0)) % 3072) }

    func split(_ kana: String) -> [String] {
        let c = kana.unicodeScalars.filter { (0x30A1...0x30FA).contains($0.value) || $0.value == 0x30FC }.map(String.init)
        var out: [String] = [], i = 0
        while i < c.count {
            if i + 1 < c.count, "ァィゥェォャュョヮ".contains(c[i + 1]), moraID[c[i] + c[i + 1]] != nil { out.append(c[i] + c[i + 1]); i += 2 } else { out.append(c[i]); i += 1 }
        }
        return out.filter { moraID[$0] != nil }
    }

    func features(_ ws: [Word]) -> (moras: [String], f: [UInt16]) {
        var names: [String] = [], f: [UInt16] = []
        for (w, k) in ws {
            var m = split(k)
            if m.isEmpty {
                if !names.isEmpty, let c = w.unicodeScalars.first, !w.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty {
                    let at = f.count - 4
                    f[at] = "、,".unicodeScalars.contains(c) ? 1 : "。.!?！？".unicodeScalars.contains(c) ? 2 : max(f[at], 3)
                }
                continue
            }
            if names.isEmpty, m[0] == "ー" { m.removeFirst() }
            let u = w.unicodeScalars, a = Self.hash(w), b = Self.hash("^" + String(u.first!)), c = Self.hash("$" + String(u.last!))
            for (j, x) in m.enumerated() { names.append(x); f += [moraID[x]!, j == 0 ? 2 : 1, 0, a, b, c] }
        }
        return (names, f)
    }

    func reading(_ sentence: String) -> String {
        let (_, ws) = words(sentence), (m, f) = features(ws)
        return Self.take(mini_reading(engine, m.joined(separator: " "), f, f.count))
    }

    /// One sentence -> 24 kHz sound.
    func say(_ sentence: String, speed: Float = 1, seed: Int = 0) -> [Float] {
        let (t, ws) = words(sentence), (m, f) = features(ws)
        if m.isEmpty { return [] }
        final class Box { var a: [Float] = [] }
        let box = Box()
        _ = mini_say(engine, t, m.joined(separator: " "), f, f.count, speed, UInt64(seed), { who, p, n in
            Unmanaged<Box>.fromOpaque(who!).takeUnretainedValue().a = Array(UnsafeBufferPointer(start: p, count: n))
        }, Unmanaged.passUnretained(box).toOpaque())
        return box.a
    }
}

/// A number in digits and the counter after it, with their sound changes.
enum Numbers {
    typealias Word = Mini.Word
    static let d = ["ゼロ", "イチ", "ニ", "サン", "ヨン", "ゴ", "ロク", "ナナ", "ハチ", "キュウ"], j = "〇一二三四五六七八九".map(String.init)
    static let short = [("イチ", "イッ"), ("ロク", "ロッ"), ("ハチ", "ハッ"), ("ジュウ", "ジュッ"), ("ヒャク", "ヒャッ"), ("ビャク", "ビャッ"), ("ピャク", "ピャッ")]
    static let some = ["イチ", "ハチ", "ジュウ"], most = ["イチ", "ハチ", "ジュウ", "ロク", "ヒャク", "ビャク", "ピャク"]
    static func cut(_ k: String, _ which: [String]) -> String {
        for (a, b) in short where which.contains(a) && k.hasSuffix(a) { return String(k.dropLast(a.count)) + b }
        return k
    }
    static let units: [String] = {
        var u: [String] = ["つ"]
        u.append(contentsOf: Tables.k.keys)
        u.append(contentsOf: Tables.s.keys)
        u.append(contentsOf: Tables.h.keys)
        u.append(contentsOf: Tables.p.keys)
        return u.sorted { $0.count > $1.count }
    }()

    // MARK: kanji numerals before a counter -> digits (chain/kanji_ja.py)

    private static let one: [Character: Int] = Dictionary(uniqueKeysWithValues: "〇一二三四五六七八九".enumerated().map { ($1, $0) })
    private static let marks = Set("〇一二三四五六七八九十百千万億兆"), tens: [Character: Int] = ["十": 10, "百": 100, "千": 1000]
    private static let bigs: [Character: Int] = ["万": 10_000, "億": 100_000_000, "兆": 1_000_000_000_000]

    static func value(_ s: [Character]) -> Int? {
        if s.allSatisfy({ one[$0] != nil }) {
            guard s.count == 1 || s.count >= 3, s[0] != "〇", s.count < 18 else { return nil }
            return s.reduce(0) { $0 * 10 + one[$1]! }
        }
        var total = 0, part = 0, digit: Int? = nil, big = 10_000_000_000_000_000, unit = 10_000
        for c in s {
            if let d = one[c] {
                if digit != nil || d == 0 { return nil }
                digit = d
            } else if let u = tens[c] {
                if u >= unit { return nil }
                part += (digit ?? 1) * u; digit = nil; unit = u
            } else if let u = bigs[c] {
                part += digit ?? 0
                if part == 0 || u >= big { return nil }
                total += part * u; part = 0; digit = nil; big = u; unit = 10_000
            }
        }
        return total + part + (digit ?? 0)
    }

    static func digits(_ text: String) -> String {
        let t = Array(text), number = { (c: Character) in marks.contains(c) || ("0"..."9").contains(c) }
        var out = "", i = 0
        while i < t.count {
            if !marks.contains(t[i]) { out.append(t[i]); i += 1; continue }
            var j = i
            while j < t.count, marks.contains(t[j]) { j += 1 }
            let run = Array(t[i..<j]), s = String(run), next = { (k: Int) -> Character? in j + k < t.count ? t[j + k] : nil }
            let before = String(t[..<i].suffix(2))
            let n = value(run)
            var ok = n != nil && !(i > 0 && Tables.before.contains(t[i - 1]))
            let lower = i > 2 && before == "分の" && number(t[i - 3]), upper = next(0) == "分" && next(1) == "の" && next(2).map(number) == true
            if ok && !lower && !upper {
                let rest = String(t[j...].prefix(6)), unit = units.first { rest.hasPrefix($0) } ?? ""
                let c = next(unit.count)
                ok = !unit.isEmpty && !(c != nil && (Tables.not[unit] ?? "").contains(c!))
                if unit == "つ" { ok = ok && run.count == 1 && n! > 0 && n! < 10 }
                if ["八代", "千歳", "千曲"].contains(s + unit) || (s == "二" && unit == "本" && next(1) == "柳") || (run.last == "千" && unit == "代") { ok = false }
                if s + unit == "一体", before == "三位" { ok = false }
                if s == "八", unit == "分", before.hasSuffix("村") { ok = false }
                if s == "十", unit == "分", !["前", "後", "間"].contains(next(1)) { ok = false }
            }
            out += ok ? String(n!) : s
            i = j
        }
        return out
    }

    static func small(_ v: Int) -> [Word] {
        var n = v, out: [Word] = []
        for (u, k, r, sp) in [(1000, "千", "セン", [3: "サンゼン", 8: "ハッセン"]), (100, "百", "ヒャク", [3: "サンビャク", 6: "ロッピャク", 8: "ハッピャク"]), (10, "十", "ジュウ", [:])] {
            let q = n / u; n %= u
            if q > 0 { out.append(((q > 1 ? j[q] : "") + k, sp[q] ?? (q > 1 ? d[q] : "") + r)) }
        }
        if n > 0 { out.append((j[n], d[n])) }
        return out
    }
    static func whole(_ v: Int) -> [Word] {
        if v == 0 { return [("〇", "ゼロ")] }
        var n = v, out: [Word] = []
        for (u, k, r) in [(1_000_000_000_000, "兆", "チョウ"), (100_000_000, "億", "オク"), (10_000, "万", "マン"), (1, "", "")] {
            let q = n / u; n %= u
            if q == 0 { continue }
            var p = small(q)
            if k == "兆" { p[p.count - 1].k = cut(p[p.count - 1].k, some) }
            out += !k.isEmpty && q == 1000 ? [("一千", "イッセン")] : p
            if !k.isEmpty { out.append((k, r)) }
        }
        return out
    }
    static func read(_ text: String, _ frac: String, _ rest: String, _ month: Bool) -> ([Word], Int) {
        let digits = text.replacingOccurrences(of: ",", with: ""), each = { (s: String) -> [Word] in s.compactMap { $0.wholeNumberValue }.map { (j[$0], d[$0]) } }
        guard !(digits.count > 1 && digits.hasPrefix("0")), digits.count <= 16, let n = Int(digits) else { return (each(digits), 0) }
        var p = whole(n), unit = units.first { rest.hasPrefix($0) }
        if !frac.isEmpty {
            p[p.count - 1].k = cut(p[p.count - 1].k, some)
            p.append(("点", "テン")); p += each(String(frac.dropFirst()))
            if ["つ", "日", "月", "時", "人"].contains(unit) { unit = nil }
        }
        guard let u = unit else { return (p, 0) }
        let after = Array(rest.prefix(3))
        if u == "分", frac.isEmpty, after.count == 3, after[1] == "の", after[2].isNumber, after[2].isASCII { return (p + [("分", "ブン")], 1) }
        let k = p[p.count - 1].k, last = frac.isEmpty ? n % 10 : frac.last!.wholeNumberValue!, l = (u as NSString).length
        if u == "つ" { return n > 0 && n < 10 ? ([(j[n] + "つ", Tables.tsu[n])], 1) : (p, 0) }
        if u == "日" || u == "日間", frac.isEmpty, let day = Tables.day[n] {
            let more = l > 1 ? "カン" : ""
            if n == 1 && !month { return ([("一", "イチ"), (u, "ニチ" + more)], l) }
            return ([(p.map { $0.w }.joined(), String(day.dropLast())), ("日", String(day.last!) + more)], l)
        }
        if u == "人", n == 1 || n == 2 { return ([(j[n] + "人", n == 1 ? "ヒトリ" : "フタリ")], 1) }
        if u == "歳" || u == "才", n == 20 { return ([("二十歳", "ハタチ")], 1) }
        var now = k, r = ""
        if let x = Tables.k[u] {
            now = cut(k, most); r = x
            if last == 3, ["階", "軒", "階建て"].contains(u) { r = (r.hasPrefix("カ") ? "ガ" : "ゲ") + r.dropFirst() }
        } else if let x = Tables.s[u] {
            now = cut(k, some); r = u == "足" && last == 3 ? "ゾク" : x
        } else if let x = Tables.h[u] {
            now = cut(k, most)
            r = now != k ? x[1] : ["サン", "ゼン", "セン", "マン"].contains(String(k.suffix(2))) ? x[2] : last == 4 && "分泊発".contains(u.first!) ? x[1] : x[0]
        } else if let x = Tables.p[u] {
            r = x.0
            if frac.isEmpty, let y = x.1[last] { now = y }
        }
        p[p.count - 1].k = now
        return (p + [(u, r)], l)
    }
}
