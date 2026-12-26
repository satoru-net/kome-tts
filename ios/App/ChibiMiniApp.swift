import SwiftUI
import AVFoundation

@main struct ChibiMiniApp: App { var body: some Scene { WindowGroup { Main() } } }

@MainActor final class Talker: ObservableObject {
    @Published var note = "準備中…"
    @Published var result = ""
    private var mini: Mini?
    private let engine = AVAudioEngine(), player = AVAudioPlayerNode()
    private let format = AVAudioFormat(standardFormatWithSampleRate: 24000, channels: 1)!

    func open() async {
        guard mini == nil else { return }
        let folder = Bundle.main.resourceURL!
        let start = Date()
        mini = await Task.detached { Mini(folder: folder) }.value
        Check.log("open \(mini != nil) state \(UIApplication.shared.applicationState.rawValue)")
        guard let mini else { note = "開けませんでした"; return }
        note = String(format: "準備できました（%.0f ミリ秒）", Date().timeIntervalSince(start) * 1000)
        guard CommandLine.arguments.contains("check") else { return }
        UIApplication.shared.isIdleTimerDisabled = true
        let more = UIApplication.shared.beginBackgroundTask()
        defer { UIApplication.shared.isIdleTimerDisabled = false; UIApplication.shared.endBackgroundTask(more) }
        await Task.detached { Check.both(mini, folder: folder) }.value
        let r = await Task.detached { Check.run(mini, want: folder.appendingPathComponent("want.txt")) }.value
        let all = ProcessInfo.processInfo.operatingSystemVersionString + "\n" + r
        try? all.write(to: URL.documentsDirectory.appendingPathComponent("result.txt"), atomically: true, encoding: .utf8)
        result = all
        Check.log("written")
        note = "準備できました"
    }

    func say(_ text: String) async {
        guard let mini else { return }
        try? AVAudioSession.sharedInstance().setCategory(.playback)
        try? AVAudioSession.sharedInstance().setActive(true)
        if player.engine == nil { engine.attach(player); engine.connect(player, to: engine.mainMixerNode, format: format) }
        if !engine.isRunning { try? engine.start() }
        player.stop(); player.play()
        for s in Mini.sentences(text) {
            let start = Date()
            let a = await Task.detached { mini.say(s) }.value
            guard !a.isEmpty, let b = AVAudioPCMBuffer(pcmFormat: format, frameCapacity: AVAudioFrameCount(a.count)) else { continue }
            b.frameLength = b.frameCapacity
            a.withUnsafeBufferPointer { b.floatChannelData![0].update(from: $0.baseAddress!, count: a.count) }
            player.scheduleBuffer(b, completionHandler: nil)
            note = String(format: "%.1f 秒の声を %.0f ミリ秒で作りました", Double(a.count) / 24000, Date().timeIntervalSince(start) * 1000)
        }
    }
}

struct Main: View {
    @StateObject private var talker = Talker()
    @State private var text = "こんにちは。何をお手伝いしましょうか？"
    var body: some View {
        NavigationStack {
            Form {
                Section { TextField("読む文", text: $text, axis: .vertical).lineLimit(3...10) }
                Section { Button("読み上げる") { Task { await talker.say(text) } }; Text(talker.note).font(.footnote) }
                if !talker.result.isEmpty { Section("Macとの照合") { Text(talker.result).font(.caption.monospaced()) } }
            }
            .navigationTitle("極小の声")
        }
        .task { await talker.open() }
    }
}
