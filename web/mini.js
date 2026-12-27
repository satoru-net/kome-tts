// kome-tts in the browser (and Node): kana with 1.7 MB in all, kanji after a reading model is loaded.
const enc = new TextEncoder(), dec = new TextDecoder();
const cutter = globalThis.Intl?.Segmenter ? new Intl.Segmenter("ja", { granularity: "word" }) : null;

export async function open(source) {
  let x;
  const put = bytes => { const p = x.alloc(bytes.length); new Uint8Array(x.memory.buffer, p, bytes.length).set(bytes); return p; };
  const page = { segment(p, n) {
    const t = dec.decode(new Uint8Array(x.memory.buffer, p, n));
    const b = enc.encode(cutter ? [...cutter.segment(t)].map(s => s.segment).join("\x1f") : t);
    const out = new Uint8Array(4 + b.length);
    new DataView(out.buffer).setUint32(0, b.length, true);
    out.set(b, 4);
    return put(out);
  } };
  const bytes = source instanceof Uint8Array ? source : await (await source).arrayBuffer();
  x = (await WebAssembly.instantiate(bytes, { page })).instance.exports;
  if (!x.open()) throw new Error("the voice could not be opened");
  const answer = () => dec.decode(new Uint8Array(x.memory.buffer, x.answer(), x.answer_len()));
  let kanji = false;
  return {
    sampleRate: 24000,
    get kanji() { return kanji; },
    /** chibi-yomi's GGUF file */
    openReader(b) { if (!x.open_reader(put(b), b.length)) throw new Error("the reading model could not be opened"); kanji = true; },
    /** a voice file of voice/micro; nothing = the standard voice */
    openVoice(b) { if (!(b ? x.open_voice(put(b), b.length) : x.open_voice(0, 0))) throw new Error("the voice could not be opened"); },
    /** true where a text cannot be read without the reading model */
    needsReader: t => !kanji && /[\p{Script=Han}々〆ヶ]/u.test(t),
    /** the timbre and the volume for a sound of another engine, which spoke it slower and lower by the timbre */
    form(pcm, timbre, volume) {
      const b = new Uint8Array(pcm.buffer, pcm.byteOffset, pcm.byteLength), n = x.form(put(b), b.length, timbre, volume);
      return new Float32Array(x.memory.buffer, x.sound(), n).slice();
    },
    sentences(t) { const b = enc.encode(t); x.split(put(b), b.length); return answer().split("\n").filter(Boolean); },
    /** how: a speed, or { speed, pitch, accent, timbre, volume, whisper }; pitch and timbre in semitones, the others 1 as the voice is, accent 0 = flat, whisper 0 to 1 */
    say(sentence, how = 1) {
      const { speed = 1, pitch = 0, accent = 1, timbre = 0, volume = 1, whisper = 0 } = typeof how === "number" ? { speed: how } : how;
      const b = enc.encode(sentence), n = x.say_as(put(b), b.length, speed, pitch, accent, timbre, volume, whisper);
      const pcm = new Float32Array(x.memory.buffer, x.sound(), n).slice(), reading = answer();
      x.marks();
      const [text, ...marks] = answer().split("\n");
      // moras: the character of `text` each one is of (counted in code points), and where in the sound it begins, 0 to 1
      return { pcm, reading, text, moras: marks.map(m => { const [at, from] = m.split(" "); return { at: +at, from: +from }; }) };
    },
  };
}
