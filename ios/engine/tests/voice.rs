//! The port against the original program: VOICE_BIN=…/chibi-tts-looped-cnn.bin VOICE_REF=par.json cargo test --release
use base64::Engine;
use chibi_mini::voice::{Say, Voice};
#[test]
fn same_sound() {
    let (Ok(bin), Ok(want)) = (std::env::var("VOICE_BIN"), std::env::var("VOICE_REF")) else { return };
    let v = Voice::open(&std::fs::read(bin).unwrap()).unwrap();
    let want: serde_json::Value = serde_json::from_slice(&std::fs::read(want).unwrap()).unwrap();
    for w in want.as_array().unwrap() {
        let n = |k: &str| w[k].as_array().unwrap().iter().map(|x| x.as_u64().unwrap() as usize).collect::<Vec<_>>();
        let b = base64::engine::general_purpose::STANDARD.decode(w["a"].as_str().unwrap()).unwrap();
        let a: Vec<f32> = b.chunks_exact(4).map(|c| f32::from_le_bytes(c.try_into().unwrap())).collect();
        let t = std::time::Instant::now();
        let y = v.sound(&n("ids"), &n("pitch"), &Say { voice: 1, speed: 1.0, shift: 0.0, range: 1.0, seed: 0 }, false).unwrap();
        let ms = t.elapsed().as_millis();
        let (d, e) = a.iter().zip(&y).fold((0f64, 0f64), |(d, e), (a, b)| (d + ((a - b) as f64).powi(2), e + (*a as f64).powi(2)));
        println!("{} samples {} / {}, error {:.1} dB, {ms} ms", w["y"], y.len(), a.len(), 10.0 * (d / e).log10());
        assert_eq!(a.len(), y.len());
        assert!(d / e < 1e-5);
    }
}
