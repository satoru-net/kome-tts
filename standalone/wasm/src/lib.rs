//! The voice alone: a reading with its accents goes in, sound comes out. Texts are UTF-8 in buffers from `alloc`.
use chibi_mini::{accent::polite, sentences, unpack, utter, voice::{Say, Voice}};
use chibi_yomi::words::Words;
use std::cell::RefCell;
use unicode_normalization::UnicodeNormalization;

#[derive(Default)]
struct App { voice: Option<Voice>, words: Option<Words>, out: Vec<u8>, pcm: Vec<f32> }
thread_local!(static APP: RefCell<App> = RefCell::new(App::default()));

fn taken(p: *mut u8, n: usize) -> Vec<u8> { if n == 0 { vec![] } else { unsafe { Vec::from_raw_parts(p, n, n) } } }
fn text(p: *mut u8, n: usize) -> String { String::from_utf8(taken(p, n)).unwrap_or_default() }
fn answered(s: String) { APP.with(|a| a.borrow_mut().out = s.into_bytes()) }

#[no_mangle]
pub extern "C" fn alloc(n: usize) -> *mut u8 { Box::into_raw(vec![0u8; n].into_boxed_slice()) as *mut u8 }

/// A voice file of voice/ or voice/micro.
#[no_mangle]
pub extern "C" fn open_voice(p: *mut u8, n: usize) -> bool {
    let v = unpack(&taken(p, n)).and_then(|b| Voice::open(&b));
    v.map(|v| APP.with(|a| a.borrow_mut().voice = Some(v))).is_ok()
}

/// The kana of English words (words.lzma).
#[no_mangle]
pub extern "C" fn open_words(p: *mut u8, n: usize) -> bool {
    let Ok(b) = unpack(&taken(p, n)) else { return false };
    let t: String = String::from_utf8_lossy(&b).nfkc().collect();
    Words::parse(&t).map(|w| APP.with(|a| a.borrow_mut().words = Some(w))).is_ok()
}

/// The sentences of a text, one a line, with English words in kana.
#[no_mangle]
pub extern "C" fn split(p: *mut u8, n: usize) {
    let t = text(p, n);
    let t = APP.with(|a| match &a.borrow().words {
        Some(w) => t.split('\n').map(|l| w.find(&l.nfkc().collect::<String>(), &Words::default()).0).collect::<Vec<_>>().join("\n"),
        None => t,
    });
    answered(sentences(&t).join("\n"));
}

/// Takes "sentence\nreading"; the reading is kana with ' where the pitch falls, / between phrases and _ for pauses.
/// Gives the number of samples (24 kHz) at `sound()`; the answer is the reading in use, or what went wrong.
#[no_mangle]
pub extern "C" fn say(p: *mut u8, n: usize, speed: f32) -> usize {
    let t = text(p, n);
    let (s, y) = t.split_once('\n').unwrap_or_default();
    let y = polite(y);
    APP.with(|a| {
        let a = &mut *a.borrow_mut();
        let got = a.voice.as_ref().ok_or("no voice".to_string()).and_then(|v| utter(v, &s.nfkc().collect::<String>(), &y, &[], &Say { speed, ..Say::default() }));
        (a.pcm, a.out) = match got { Ok(pcm) => (pcm, y.into_bytes()), Err(e) => (vec![], e.into_bytes()) };
        a.pcm.len()
    })
}

#[no_mangle]
pub extern "C" fn sound() -> *const f32 { APP.with(|a| a.borrow().pcm.as_ptr()) }
#[no_mangle]
pub extern "C" fn answer() -> *const u8 { APP.with(|a| a.borrow().out.as_ptr()) }
#[no_mangle]
pub extern "C" fn answer_len() -> usize { APP.with(|a| a.borrow().out.len()) }

/// Opens a compressed file; the bytes are the answer.
#[no_mangle]
pub extern "C" fn unpacked(p: *mut u8, n: usize) -> bool {
    unpack(&taken(p, n)).map(|b| APP.with(|a| a.borrow_mut().out = b)).is_ok()
}
