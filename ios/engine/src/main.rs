//! jmini-tts "text" [out.wav]      one file, everything inside; on Windows the system reads the kanji.
//! jmini-tts --lines < sentences   the reading of each line, for checks
//! jmini-tts --words words.txt     the same with the words of another reader (one line a call, surface US kana, joined by RS)
use chibi_mini::{sentences, text, unpack, Mini};
use std::io::{BufRead, Write};

static VOICE: &[u8] = include_bytes!("../../App/Data/voice.lzma");
static ACCENT: &[u8] = include_bytes!("../../App/Data/accent.lzma");
// each system makes its own mistakes
#[cfg(windows)]
static FIX: &[u8] = include_bytes!("../../App/Data/fix-win.lzma");
#[cfg(not(windows))]
static FIX: &[u8] = include_bytes!("../../App/Data/fix.lzma");

#[cfg(windows)]
fn system(t: &str) -> Vec<text::Word> {
    use unicode_normalization::UnicodeNormalization;
    use windows::{core::HSTRING, Globalization::JapanesePhoneticAnalyzer};
    let c: Vec<char> = t.chars().collect();
    let (mut out, mut at) = (vec![], 0);
    while at < c.len() {
        // at most 100 characters at once
        let mut n = (c.len() - at).min(100);
        if at + n < c.len() { if let Some(i) = c[at..at + n].iter().rposition(|x| "、。」 ".contains(*x)) { n = i + 1 } }
        let s: String = c[at..at + n].iter().collect();
        match JapanesePhoneticAnalyzer::GetWords(&HSTRING::from(&s)) {
            Ok(v) => for p in &v {
                let w: String = p.DisplayText().unwrap_or_default().to_string_lossy().nfkc().collect();
                let y: String = p.YomiText().unwrap_or_default().to_string_lossy().nfkc().collect();
                out.push(text::word(&w, &y));
            },
            Err(e) => { eprintln!("Windows could not read this: {e}"); out.push((s, String::new())) }
        }
        at += n;
    }
    out
}
#[cfg(not(windows))]
fn system(t: &str) -> Vec<text::Word> { vec![text::word(t, "")] }

fn main() {
    #[cfg(windows)]
    unsafe { let _ = windows::Win32::System::WinRT::RoInitialize(windows::Win32::System::WinRT::RO_INIT_SINGLETHREADED); }
    let a: Vec<String> = std::env::args().skip(1).collect();
    let m = Mini::from_bytes(VOICE, ACCENT).expect("cannot open the voice");
    let fix = text::fix_table(&String::from_utf8(unpack(FIX).expect("the table inside is broken")).expect("the table inside is broken"));
    let mut given = a.iter().position(|x| x == "--words").map(|i| {
        let f = std::io::BufReader::new(std::fs::File::open(&a[i + 1]).expect("words file"));
        f.lines().map(|l| l.unwrap())
    });
    let mut reader = |t: &str| match given.as_mut() {
        Some(g) => g.next().expect("too few word lines").split('\u{1e}').filter(|x| !x.is_empty())
            .map(|x| { let (w, k) = x.split_once('\u{1f}').unwrap(); (w.to_string(), k.to_string()) }).collect(),
        None => system(t),
    };
    if a.iter().any(|x| x == "--lines" || x == "--words") {
        let mut out = std::io::stdout().lock();
        for l in std::io::stdin().lock().lines() {
            let (_, ws) = text::words(&m.prepare(&l.unwrap()), &fix, &mut reader);
            let kana: String = ws.iter().map(|w| w.1.as_str()).collect();
            let (n, f) = text::features(&ws);
            let y = m.reading(&n.iter().map(String::as_str).collect::<Vec<_>>(), &f).map_or(String::new(), |r| r.0);
            writeln!(out, "{kana}\t{y}").unwrap();
        }
        return;
    }
    let Some(t) = a.first() else { println!("jmini-tts \"読む文\" [out.wav]"); return };
    let start = std::time::Instant::now();
    let mut pcm: Vec<f32> = vec![];
    for s in sentences(t) {
        let (p, ws) = text::words(&m.prepare(&s), &fix, &mut reader);
        let (n, f) = text::features(&ws);
        let n: Vec<&str> = n.iter().map(String::as_str).collect();
        println!("{}", m.reading(&n, &f).map_or(String::new(), |r| r.0));
        match m.say(&p, &n, &f, 1.0, 0) {
            Ok(v) => { if !pcm.is_empty() { pcm.extend([0.0; 4800]) } pcm.extend(v) }
            Err(e) => eprintln!("{e}"),
        }
    }
    let took = start.elapsed().as_secs_f64();
    let mut w: Vec<u8> = b"RIFF".to_vec();
    w.extend((36 + pcm.len() as u32 * 2).to_le_bytes());
    w.extend(b"WAVEfmt \x10\0\0\0\x01\0\x01\0\xc0\x5d\0\0\x80\xbb\0\0\x02\0\x10\0data");
    w.extend((pcm.len() as u32 * 2).to_le_bytes());
    for x in &pcm { w.extend(((x.clamp(-1.0, 1.0) * 32767.0) as i16).to_le_bytes()) }
    let path = a.get(1).map_or("out.wav", |s| s);
    std::fs::write(path, w).expect("cannot write the file");
    println!("{path}: {:.1} s of sound in {:.3} s", pcm.len() as f64 / 24000.0, took);
}
