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
    sentences(t) { const b = enc.encode(t); x.split(put(b), b.length); return answer().split("\n").filter(Boolean); },
    say(sentence, speed = 1) {
      const b = enc.encode(sentence), n = x.say(put(b), b.length, speed);
      return { pcm: new Float32Array(x.memory.buffer, x.sound(), n).slice(), reading: answer() };
    },
  };
}
