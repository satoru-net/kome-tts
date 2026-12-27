//! The small voice in the browser. Without a reading model it reads kana, with the words cut by the page (Intl.Segmenter);
//! with chibi-yomi loaded it reads kanji too. Texts go in and out as UTF-8 in buffers from `alloc`.
use chibi_core::{gguf, memory::leak_aligned};
use chibi_mini::{faster, good, louder, sentences, sources, text, timed, unpack, utter, voice::Say, Mini};
use chibi_yomi::{model::Model as Reader, words::{split_moras, Words}};
use std::cell::RefCell;
use unicode_normalization::UnicodeNormalization;

static VOICE: &[u8] = include_bytes!("../../ios/App/Data/voice.lzma");
static ACCENT: &[u8] = include_bytes!("../../ios/App/Data/accent.lzma");
static WORDS: &[u8] = include_bytes!("../words.lzma");

struct App { mini: Mini, words: Words, reader: Option<Reader<'static>>, out: Vec<u8>, pcm: Vec<f32>, /// the text as it was read, then a line for each mora: its character and where it begins (0 to 1)
    marks: String }
thread_local!(static APP: RefCell<Option<App>> = const { RefCell::new(None) });

#[link(wasm_import_module = "page")]
extern "C" {
    /// Cuts a text into words: gives a buffer from `alloc` with a u32 length and the words joined by U+001F.
    fn segment(p: *const u8, n: usize) -> *mut u8;
}

fn system(t: &str) -> Vec<text::Word> {
    let s = unsafe {
        let p = segment(t.as_ptr(), t.len());
        let n = (p as *const u32).read_unaligned() as usize;
        String::from_utf8(Vec::from_raw_parts(p, 4 + n, 4 + n)[4..].to_vec()).unwrap_or_default()
    };
    s.split('\u{1f}').filter(|w| !w.is_empty()).map(|w| text::word(w, w)).collect()
}

fn taken(p: *mut u8, n: usize) -> Vec<u8> { if n == 0 { vec![] } else { unsafe { Vec::from_raw_parts(p, n, n) } } }

#[no_mangle]
pub extern "C" fn alloc(n: usize) -> *mut u8 {
    Box::into_raw(vec![0u8; n].into_boxed_slice()) as *mut u8
}

#[no_mangle]
pub extern "C" fn open() -> bool {
    let Ok(tsv) = unpack(WORDS) else { return false };
    let tsv: String = String::from_utf8_lossy(&tsv).nfkc().collect();
    let (Ok(mini), Ok(words)) = (Mini::from_bytes(VOICE, ACCENT), Words::parse(&tsv)) else { return false };
    APP.with(|a| *a.borrow_mut() = Some(App { mini, words, reader: None, out: vec![], pcm: vec![], marks: String::new() }));
    true
}

/// Another voice file, in a buffer from `alloc`; without bytes the voice inside.
#[no_mangle]
pub extern "C" fn open_voice(p: *mut u8, n: usize) -> bool {
    let b = taken(p, n);
    APP.with(|a| a.borrow_mut().as_mut().is_some_and(|a| a.mini.set_voice(if b.is_empty() { VOICE } else { &b }).is_ok()))
}

/// chibi-yomi's GGUF file, in a buffer from `alloc`.
#[no_mangle]
pub extern "C" fn open_reader(p: *mut u8, n: usize) -> bool {
    let b = taken(p, n);
    let Ok(r) = gguf::read(leak_aligned(&b)).and_then(|g| Reader::new(&g)) else { return false };
    APP.with(|a| if let Some(a) = a.borrow_mut().as_mut() { a.reader = Some(r) });
    true
}

/// The sentences of a text, one a line. The answer is at `answer()`, `answer_len()`.
#[no_mangle]
pub extern "C" fn split(p: *mut u8, n: usize) {
    let t = String::from_utf8(taken(p, n)).unwrap_or_default();
    APP.with(|a| if let Some(a) = a.borrow_mut().as_mut() { a.out = sentences(&t).join("\n").into_bytes() });
}

/// One sentence -> samples (24 kHz) at `sound()`; the reading is the answer.
#[no_mangle]
pub extern "C" fn say(p: *mut u8, n: usize, speed: f32) -> usize { say_as(p, n, speed, 0.0, 1.0, 0.0, 1.0, 0.0) }

/// The size of the mouth, in semitones: a sound that was spoken lower and slower by as much, played faster. And the loudness.
fn formed(mut pcm: Vec<f32>, timbre: f32, volume: f32) -> Vec<f32> {
    if timbre != 0.0 && !pcm.is_empty() { pcm = faster(&pcm, 2f64.powf(timbre as f64 / 12.0)) }
    if volume != 1.0 { louder(&mut pcm, volume) }
    pcm
}

/// The same for a sound of another engine: `n` bytes of samples in a buffer from `alloc`.
#[no_mangle]
pub extern "C" fn form(p: *mut u8, n: usize, timbre: f32, volume: f32) -> usize {
    let x: Vec<f32> = taken(p, n).chunks_exact(4).map(|b| f32::from_le_bytes([b[0], b[1], b[2], b[3]])).collect();
    APP.with(|a| a.borrow_mut().as_mut().map_or(0, |a| { a.pcm = formed(x, timbre, volume); a.pcm.len() }))
}

/// `say` with everything that can be set: pitch and timbre in semitones, the others 1 as the voice is; accent 0 is flat; whisper from 0 to 1.
#[no_mangle]
pub extern "C" fn say_as(p: *mut u8, n: usize, speed: f32, pitch: f32, accent: f32, timbre: f32, volume: f32, whisper: f32) -> usize {
    let s = String::from_utf8(taken(p, n)).unwrap_or_default();
    APP.with(|a| {
        let mut a = a.borrow_mut();
        let Some(a) = a.as_mut() else { return 0 };
        let how = Say { speed: speed / 2f32.powf(timbre / 12.0), shift: pitch - timbre, range: accent, whisper, ..Say::default() };
        a.marks.clear();
        let got = match &a.reader {
            Some(r) => {
                let (t, spans) = a.words.find(&a.mini.prepare(&s), &Words::default());
                r.stages(&t, &spans).map_err(|e| format!("{e:?}")).and_then(|st| {
                    let kana = r.aligned(&st.logits);
                    let o = r.output(st);
                    let y = good(&t, o.tokens, &kana, &spans);
                    let (pcm, starts) = timed(a.mini.voice(), &t, &y, &o.long, &how)?;
                    let (of, moras) = (sources(&kana, &spans), split_moras(&y.replace(['\'', '/', '_', '？'], "")));
                    if moras.len() == starts.len() {
                        a.marks = t.replace('\n', " ");
                        let mut k = 0;
                        for (m, s) in moras.iter().zip(starts) {
                            if let Some(i) = of.get(k) { a.marks += &format!("\n{i} {s:.4}") }
                            k += m.chars().count();
                        }
                    }
                    Ok((pcm, y))
                })
            }
            None => {
                let (t, ws) = text::words(&a.mini.prepare(&s), &text::Fix::from(FIXED.map(|(k, v)| (k.to_string(), v.to_string()))), &mut system);
                let (m, f) = text::features(&ws);
                let m: Vec<&str> = m.iter().map(String::as_str).collect();
                a.mini.reading(&m, &f).and_then(|(y, l)| Ok((utter(a.mini.voice(), &t, &y, &l, &how)?, y)))
            }
        };
        match got {
            Ok((pcm, y)) => { a.pcm = formed(pcm, timbre, volume); a.out = y.into_bytes() }
            Err(e) => { a.pcm = vec![]; a.out = e.into_bytes() }
        }
        a.pcm.len()
    })
}
/// Kana words whose は is not read as it is written.
const FIXED: [(&str, &str); 6] = [("|こんにちは|", "コンニチワ"), ("|こんばんは|", "コンバンワ"), ("|では|", "デワ"), ("|には|", "ニワ"), ("|とは|", "トワ"), ("|それでは|", "ソレデワ")];

/// Where the moras of the last `say` are, as the answer.
#[no_mangle]
pub extern "C" fn marks() { APP.with(|a| if let Some(a) = a.borrow_mut().as_mut() { a.out = std::mem::take(&mut a.marks).into_bytes() }) }

#[no_mangle]
pub extern "C" fn sound() -> *const f32 { APP.with(|a| a.borrow().as_ref().map_or(std::ptr::null(), |a| a.pcm.as_ptr())) }
#[no_mangle]
pub extern "C" fn answer() -> *const u8 { APP.with(|a| a.borrow().as_ref().map_or(std::ptr::null(), |a| a.out.as_ptr())) }
#[no_mangle]
pub extern "C" fn answer_len() -> usize { APP.with(|a| a.borrow().as_ref().map_or(0, |a| a.out.len())) }
