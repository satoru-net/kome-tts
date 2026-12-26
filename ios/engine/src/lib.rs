//! The small voice for Swift. Swift reads the words with the system's tokenizer; this gives accents and sound.
use std::ffi::{c_char, c_void, CStr, CString};
use std::panic::{catch_unwind, AssertUnwindSafe};

use chibi_yomi::layer1::layer1;
use unicode_normalization::UnicodeNormalization;

pub mod accent;
mod tables;
pub mod text;
pub mod voice;
use voice::{Say, Voice};
#[allow(dead_code)]
mod front;

/// A file in the xz container, or as it is.
pub fn unpack(b: &[u8]) -> Result<Vec<u8>, String> {
    if !b.starts_with(b"\xfd7zXZ") { return Ok(b.to_vec()) }
    let mut out = vec![];
    lzma_rs::xz_decompress(&mut &b[..], &mut out).map_err(|e| format!("{e:?}"))?;
    Ok(out)
}

/// The voice file is quiet.
const GAIN: f32 = 1.6;

pub struct Mini { voice: Voice, accent: accent::Accent }

impl Mini {
    pub fn open(voice: &str, accent: &str) -> Result<Self, String> {
        let file = |p: &str| std::fs::read(p).map_err(|e| format!("{p}: {e}"));
        Self::from_bytes(&file(voice)?, &file(accent)?)
    }

    pub fn from_bytes(voice: &[u8], accent: &[u8]) -> Result<Self, String> {
        Ok(Self { voice: Voice::open(&unpack(voice)?)?, accent: accent::Accent::open(&unpack(accent)?)? })
    }

    /// Another voice file (voice/micro), the same readings and accents.
    pub fn set_voice(&mut self, voice: &[u8]) -> Result<(), String> { self.voice = Voice::open(&unpack(voice)?)?; Ok(()) }

    pub fn prepare(&self, text: &str) -> String { text.nfkc().collect::<String>().trim().to_string() }

    /// The reading with its marks, and which moras are long.
    pub fn reading(&self, moras: &[&str], features: &[u16]) -> Result<(String, Vec<bool>), String> {
        if moras.is_empty() || features.len() != moras.len() * 6 { return Err("moras and features differ".into()) }
        if features.chunks_exact(6).any(|r| r[0] >= 192 || r[1] > 3 || r[2] > 3 || r[3..].iter().any(|h| *h >= 3072)) { return Err("a feature is out of range".into()) }
        let p = self.accent.run(features);
        let mut y = String::new();
        for (i, ((fall, bound), m)) in accent::decode(&p).into_iter().zip(moras).enumerate() {
            y.push_str(m);
            if fall == 1 { y.push('\'') }
            if i + 1 < moras.len() && bound > 0 { y.push(if bound == 1 { '/' } else { '_' }) }
        }
        Ok((accent::polite(&y), p.chunks_exact(7).map(|r| r[6] > r[5]).collect()))
    }

    pub fn say(&self, text: &str, moras: &[&str], features: &[u16], speed: f32, seed: u64) -> Result<Vec<f32>, String> {
        let (y, long) = self.reading(moras, features)?;
        self.sound(text, &y, &long, speed, seed)
    }

    /// A reading with its marks -> 24 kHz sound.
    pub fn sound(&self, text: &str, y: &str, long: &[bool], speed: f32, seed: u64) -> Result<Vec<f32>, String> { utter(&self.voice, text, y, long, speed, seed) }
}

/// A reading with its marks -> 24 kHz sound, with the voice alone.
pub fn utter(voice: &Voice, text: &str, y: &str, long: &[bool], speed: f32, seed: u64) -> Result<Vec<f32>, String> {
    let l = layer1(text, y, long).map_err(|e| format!("{e:?}"))?;
    let known: Vec<String> = voice::SYMBOLS.split(' ').map(String::from).collect();
    let (ids, stress) = front::ids(&l.symbols, &l.pitch, &known, 4).ok_or("nothing to say")?;
    if ids.len() > 1000 { return Err("too long".into()) }
    // 1 = "mio"
    let mut pcm = voice.sound(&ids, &stress, &Say { voice: 1, speed, shift: 0.0, range: 1.0, seed }, true)?;
    let top = pcm.iter().fold(0f32, |a, x| a.max(x.abs()));
    let gain = GAIN.min(0.99 / top.max(1e-6));
    pcm.iter_mut().for_each(|x| *x *= gain);
    Ok(pcm)
}

pub fn sentences(text: &str) -> Vec<String> { front::sentences(&front::finished(text)) }

unsafe fn text<'a>(p: *const c_char) -> &'a str { if p.is_null() { "" } else { CStr::from_ptr(p).to_str().unwrap_or("") } }
fn give(s: String) -> *mut c_char { CString::new(s).unwrap_or_default().into_raw() }

/// # Safety
/// All strings end in 0.
#[no_mangle]
pub unsafe extern "C" fn mini_open(voice: *const c_char, accent: *const c_char) -> *mut Mini {
    match catch_unwind(|| Mini::open(text(voice), text(accent))) {
        Ok(Ok(m)) => Box::into_raw(Box::new(m)),
        Ok(Err(e)) => { eprintln!("mini: {e}"); std::ptr::null_mut() }
        Err(_) => std::ptr::null_mut(),
    }
}
/// # Safety
/// `s` came from this library.
#[no_mangle]
pub unsafe extern "C" fn mini_free(s: *mut c_char) { if !s.is_null() { drop(CString::from_raw(s)) } }
/// # Safety
/// `t` ends in 0. One sentence a line.
#[no_mangle]
pub unsafe extern "C" fn mini_sentences(t: *const c_char) -> *mut c_char { give(sentences(text(t)).join("\n")) }
/// # Safety
/// `m` came from mini_open.
#[no_mangle]
pub unsafe extern "C" fn mini_prepare(m: *const Mini, t: *const c_char) -> *mut c_char { give((*m).prepare(text(t))) }
/// # Safety
/// `moras` are joined by spaces; `f` has six numbers for each.
#[no_mangle]
pub unsafe extern "C" fn mini_reading(m: *const Mini, moras: *const c_char, f: *const u16, n: usize) -> *mut c_char {
    let v: Vec<&str> = text(moras).split_whitespace().collect();
    let f = if n == 0 { &[] } else { std::slice::from_raw_parts(f, n) };
    give(catch_unwind(AssertUnwindSafe(|| (*m).reading(&v, f))).ok().and_then(|r| r.ok()).map_or(String::new(), |r| r.0))
}
/// # Safety
/// As mini_reading. Calls `to` once with the sound, 24 kHz.
#[no_mangle]
pub unsafe extern "C" fn mini_say(m: *const Mini, t: *const c_char, moras: *const c_char, f: *const u16, n: usize, speed: f32, seed: u64, to: extern "C" fn(*mut c_void, *const f32, usize), who: *mut c_void) -> bool {
    let v: Vec<&str> = text(moras).split_whitespace().collect();
    let f = if n == 0 { &[] } else { std::slice::from_raw_parts(f, n) };
    match catch_unwind(AssertUnwindSafe(|| (*m).say(text(t), &v, f, speed, seed))) {
        Ok(Ok(p)) => { to(who, p.as_ptr(), p.len()); true }
        Ok(Err(e)) => { eprintln!("mini: {e}"); false }
        Err(_) => false,
    }
}
