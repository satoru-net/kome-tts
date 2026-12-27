// Compares the voices. Every sound is made here, in the browser, when a button is pressed.
import { open } from "./mini.js";
import { picture } from "./faces.js";
const $ = id => document.getElementById(id), rows = [...document.querySelectorAll("[data-voice]")], chips = [...document.querySelectorAll(".chips button")];
const FILES = [["kome.wasm", 1.0], ["chibi-yomi-int4.gguf", 6.8]];
// how to speak: in percent, 100 is the voice as it is; gap in seconds
const PLAIN = { speed: 100, pitch: 100, accent: 100, timbre: 100, volume: 100, gap: .2, flat: false, whisper: 0, low: 0, crowd: 0, shake: 0, wobble: 0, mask: 0, rough: 0, muffle: 0, phone: 0, noise: 0, breath: 0, echo: 0, reverb: 0 };
const GROUPS = {
  "基本": {
    "標準": {}, "ゆっくり": { speed: 75, gap: .5 }, "早口": { speed: 160, gap: .1 },
    "落ち着いた声": { speed: 90, pitch: 80, accent: 80, timbre: 90 }, "幼い声": { pitch: 112, timbre: 120 },
    "感情たっぷり": { speed: 95, accent: 170, gap: .3 }, "ささやき": { speed: 82, accent: 80, gap: .5, whisper: 80 }, "ヒソヒソ声": { speed: 128, volume: 45, pitch: 104, accent: 55, timbre: 106, gap: .15, whisper: 100 },
  },
  "人物": {
    "眠そう": { speed: 62, volume: 80, pitch: 88, accent: 45, gap: 1 }, "おばあさん": { speed: 68, pitch: 62, accent: 90, timbre: 95, gap: .9, whisper: 35, shake: 65 },
    "酔っぱらい": { speed: 70, pitch: 85, accent: 150, timbre: 90, gap: .6, wobble: 75 },
    "めっちゃ低い声": { speed: 82, volume: 125, pitch: 25, accent: 70, timbre: 80, gap: .5 }, "大男": { speed: 80, volume: 120, pitch: 34, timbre: 75, gap: .5 }, "犯罪者風（低い声）": { pitch: 37, accent: 70, timbre: 73, gap: .3, mask: 65 },
    "犯罪者風（高い声）": { speed: 105, pitch: 160, accent: 70, timbre: 126, gap: .3, mask: 60 }, "大勢の声": { speed: 88, gap: .5, low: 45, crowd: 100, reverb: 20 },
  },
  "ファンタジー": {
    "神の声": { speed: 72, pitch: 42, accent: 80, timbre: 84, gap: .9, reverb: 85, echo: 25, low: 45 },
    "魔王": { speed: 72, volume: 120, pitch: 31, accent: 90, timbre: 68, gap: .7, reverb: 40, low: 80, mask: 20 },
    "暗黒の仮面": { speed: 78, volume: 120, pitch: 27, accent: 60, timbre: 70, gap: .6, low: 25, mask: 22, muffle: 22, breath: 85, reverb: 18 },
    "妖精": { speed: 105, pitch: 150, accent: 140, timbre: 124, gap: .4, reverb: 60, echo: 35, whisper: 15 },
    "小人": { speed: 125, pitch: 150, accent: 120, timbre: 135 },
    "幽霊": { speed: 60, pitch: 118, accent: 35, timbre: 94, gap: 1.2, reverb: 90, whisper: 70, shake: 35 },
    "ゾンビ": { speed: 55, volume: 120, pitch: 31, accent: 30, timbre: 78, gap: 1, whisper: 30, wobble: 35, rough: 40 },
  },
  "機械": {
    "ロボット": { speed: 95, pitch: 90, timbre: 92, gap: .3, flat: true, mask: 45 }, "壊れたロボット": { speed: 80, pitch: 80, gap: .5, flat: true, mask: 90, rough: 50, wobble: 65 },
    "人工知能": { speed: 102, pitch: 112, accent: 35, timbre: 95, gap: .4, crowd: 55, echo: 15, reverb: 30 }, "宇宙人": { speed: 110, pitch: 165, timbre: 82, flat: true, shake: 70 },
  },
  "場所・音": {
    "電話": { phone: 75 }, "古いラジオ": { speed: 90, pitch: 92, accent: 115, gap: .4, phone: 65, noise: 75, wobble: 30 },
    "メガホン": { volume: 150, pitch: 115, accent: 130, phone: 80, rough: 100, echo: 20 }, "館内放送": { speed: 84, pitch: 106, gap: .9, phone: 50, reverb: 50, echo: 30 },
    "大聖堂": { speed: 85, gap: 1.2, reverb: 100 }, 
    "やまびこ": { speed: 85, volume: 120, pitch: 108, accent: 125, gap: 1.6, reverb: 10, echo: 95 },
    "水の中": { speed: 85, muffle: 68, wobble: 55, reverb: 25 }, 
  },
};
const PRESETS = Object.entries(GROUPS).flatMap(([group, l]) => Object.entries(l).map(([name, s]) => ({ group, name, set: { ...PLAIN, ...s } })));
let set = { ...PLAIN }, own = [];
const same = (a, b) => Object.keys(PLAIN).every(k => a[k] === b[k]), semitones = p => 12 * Math.log2(p / 100);
const how = s => ({ speed: s.speed / 100, pitch: semitones(s.pitch), accent: s.flat ? 0 : s.accent / 100, timbre: semitones(s.timbre), volume: s.volume / 100, whisper: s.whisper / 100 });
const audio = new Audio(), wave = $("wave"), made = new Map();
let engine, reader, voice = "16kb", shown = null, busy = false, turn = 0, queue = [], round = null, loop = false;

const bytes = async (f, seen) => {
  const r = await fetch(f);
  if (!r.ok) throw new Error(f + " " + r.status);
  if (!seen) return new Uint8Array(await r.arrayBuffer());
  const chunks = [];
  for (const rd = r.body.getReader(); ;) {
    const { done, value } = await rd.read();
    if (done) return new Uint8Array(await new Blob(chunks).arrayBuffer());
    chunks.push(value);
    seen(value.length);
  }
};
async function load() {
  const total = FILES.reduce((a, f) => a + f[1], 0);
  let got = 0;
  const seen = n => { got += n / 1e6; $("state").textContent = `ダウンロード中 ${Math.min(got, total).toFixed(1)} / ${total.toFixed(1)} MB`; };
  const parts = await Promise.all(FILES.map(([f]) => bytes(f, seen))), v = await open(parts[0]);
  v.openReader(reader = parts[1]);
  return v;
}
function wav(list) {
  const n = list.reduce((a, p) => a + p.length, 0), b = new DataView(new ArrayBuffer(44 + n * 2));
  const word = (at, s) => [...s].forEach((c, i) => b.setUint8(at + i, c.charCodeAt(0)));
  word(0, "RIFF"); b.setUint32(4, 36 + n * 2, true); word(8, "WAVEfmt "); b.setUint32(16, 16, true); b.setUint16(20, 1, true); b.setUint16(22, 1, true);
  b.setUint32(24, 24000, true); b.setUint32(28, 48000, true); b.setUint16(32, 2, true); b.setUint16(34, 16, true); word(36, "data"); b.setUint32(40, n * 2, true);
  let at = 44;
  for (const p of list) for (const x of p) { b.setInt16(at, Math.max(-1, Math.min(1, x)) * 32767, true); at += 2; }
  return new Blob([b.buffer], { type: "audio/wav" });
}
/** The same as MP3, 96 kbit/s; the encoder (LAME in JavaScript) is fetched when it is first needed. */
async function mp3(pcm) {
  const { Mp3Encoder } = await import("./lamejs.js"), e = new Mp3Encoder(1, 24000, 96), x = new Int16Array(pcm.length), out = [];
  for (let i = 0; i < x.length; i++) x[i] = Math.max(-1, Math.min(1, pcm[i])) * 32767;
  for (let i = 0; i < x.length; i += 1152) out.push(new Uint8Array(e.encodeBuffer(x.subarray(i, i + 1152))));
  out.push(new Uint8Array(e.flush()));
  return new Blob(out, { type: "audio/mpeg" });
}
const SILENT = URL.createObjectURL(wav([new Float32Array(240)]));
const FIRST = $("state").textContent;
const text = () => $("text").value.trim(), example = () => chips.find(c => c.dataset.text === text())?.dataset.example;
const button = v => rows.find(b => b.dataset.voice === v), say = t => { $("state").textContent = t; };
const playing = () => busy || (shown && !audio.paused && audio.src !== SILENT);

/** The models kome-tts comes from: their own engines, unchanged, fetched when first chosen. A sentence -> sound. */
const REF = {
  async mame() {
    const { load } = await import("./ref/mame/src/index.js"), m = await load();
    return (s, h) => m.speak(s, { voice: "mio", speed: h.speed / 2 ** (h.timbre / 12), pitch: h.pitch - h.timbre, intonation: h.accent }).audio.map(x => Math.max(-1, Math.min(1, x * 1.6)));   // its voice file is quiet: about as loud as kome-tts
  },
  async chibi() {
    const [tts, yomi, model, words] = await Promise.all([import("./ref/chibi/js/tts.js"), import("./ref/chibi/js/yomi.js"), bytes("ref/chibi/chibi-tts-int4.gguf"), bytes("ref/chibi/words.tsv")]);
    const c = await tts.load(model, { reader: await yomi.load(reader, { words: new TextDecoder().decode(words) }) });
    return (s, h) => {
      // its `speak` sets the speed only; the engine below it takes the pitch too
      const list = [...c.utterances(s)].map(u => c.synthesizer.synthesize(Uint32Array.from(u.ids), Uint32Array.from(u.stress), c.voices.indexOf("mio"),
        h.speed / 2 ** (h.timbre / 12), (h.pitch - h.timbre) * Math.LN2 / 12, h.accent, 0, new Float32Array(0), new Float32Array(0), undefined));
      const out = joined(list);
      tts.limitPeak(out);
      return out;
    };
  },
}, refs = {};

const joined = list => {
  const pcm = new Float32Array(list.reduce((a, p) => a + p.length, 0));
  let at = 0;
  for (const p of list) { pcm.set(p, at); at += p.length; }
  return pcm;
};
/** Which character of `a` each one of `b` is; a stretch written differently (an English word read as kana) is the first of the stretch it stands for. */
function pairs(a, b) {
  const w = b.length + 1, best = new Uint16Array((a.length + 1) * w);
  for (let i = a.length - 1; i >= 0; i--) for (let j = b.length - 1; j >= 0; j--) best[i * w + j] = a[i] === b[j] ? best[(i + 1) * w + j + 1] + 1 : Math.max(best[(i + 1) * w + j], best[i * w + j + 1]);
  const out = [];
  for (let i = 0, j = 0; j < b.length;) {
    if (i < a.length && a[i] === b[j]) { out.push(i++); j++; }
    else if (i < a.length && best[(i + 1) * w + j] > best[i * w + j + 1]) i++;
    else { out.push(Math.min(i, a.length - 1)); j++; }
  }
  return out;
}
const cutter = globalThis.Intl?.Segmenter ? new Intl.Segmenter("ja", { granularity: "word" }) : null;
const ENDING = /^(\p{Script=Hiragana}{1,2}|しょう|ました|ません|ましょう)$/u, APART = /^(は|が|を|に|で|と|も|の|へ|や|か|ね|よ|から|まで|より|だけ|など|です|でも|には|では|とは|この|その|あの|どの|ある|よう|こと|もの|ため|とき)$/;
const LETTER = /[\p{L}\p{N}]/u;
/** The words of the text t in the order they are spoken: [{ from (samples), start, end }], from what was said of each sentence. */
function spoken(t, said) {
  // the text as the reader sees it, each character with its place in t
  const chars = [], place = [];
  let at = 0;
  for (const c of t) { for (const x of c.normalize("NFKC")) if (/\S/.test(x)) { chars.push(x); place.push(at); } at += c.length; }
  const words = cutter ? [...cutter.segment(t)].map(s => ({ start: s.index, end: s.index + s.segment.length, letters: LETTER.test(s.segment) }))
    : [...t.matchAll(/[\p{Script=Han}々]+\p{Script=Hiragana}*|[^\p{Script=Han}々\s]+/gu)].map(m => ({ start: m.index, end: m.index + m[0].length, letters: LETTER.test(m[0]) }));
  // the browser cuts endings to pieces (停|まり|ま|せん): they go back to their word; お and ご go to the next one
  const cut = w => t.slice(w.start, w.end);
  for (let i = 1; i < words.length; i++) {
    const a = words[i - 1], b = words[i];
    if (!a.letters || !b.letters) continue;
    if (cut(a) === "ちゃん" && cut(b).length > 1 && cut(b)[0] === "と") { a.end++; b.start++; continue; }
    if (/^[おご御]$/.test(cut(a)) || ENDING.test(cut(b)) && !APART.test(cut(b)) && !APART.test(cut(a))) { a.end = b.end; words.splice(i--, 1); }
  }
  // all sentences at once, so that a word that comes twice is not taken for the other one
  const read = [], first = [];
  for (const s of said) { first.push(read.length); read.push(...s.text); }
  const solid = read.map((c, i) => [c, i]).filter(([c]) => /\S/.test(c)), to = pairs(chars, solid.map(s => s[0])), where = [];
  solid.forEach(([, i], k) => { where[i] = place[to[k]]; });
  const out = [];
  said.forEach((s, n) => { for (const m of s.moras) {
    const p = where[first[n] + m.at], i = words.findIndex(w => p >= w.start && p < w.end), last = out[out.length - 1];
    if (i < 0 || !words[i].letters || last && i <= last.i) continue;
    out.push({ i, from: s.begin + m.from * s.length, start: words[i].start, end: words[i].end });
  } });
  // a word that has no sound of its own (the second half of 今日) goes with the one before it
  out.forEach((o, k) => { for (let i = o.i + 1; i < (out[k + 1]?.i ?? words.length) && words[i].letters; i++) o.end = words[i].end; });
  return out;
}
const power = x => { let a = 0; for (const v of x) a += v * v; return Math.sqrt(a / Math.max(1, x.length)); };
/** The voice through a machine: a hum multiplied into it. */
const masked = (x, much) => x.map((v, i) => { const d = Math.tanh(v * (1 + 4 * much)) / (1 + 2 * much); return d * (1 - much * .8 + much * 1.3 * Math.sin(2 * Math.PI * 52 * i / 24000)); });
/** Only what is below (or above) a pitch, 24 dB an octave. */
function passed(x, hz, above) {
  const w = 2 * Math.PI * Math.min(hz, 11500) / 24000, c = Math.cos(w);
  for (const q of [.5412, 1.3066]) {
    const a = Math.sin(w) / (2 * q), n = 1 + a, b1 = (above ? -1 - c : 1 - c) / n, b0 = Math.abs(b1) / 2, a1 = -2 * c / n, a2 = (1 - a) / n, y = new Float32Array(x.length);
    let p = 0, pp = 0, o = 0, oo = 0;
    for (let i = 0; i < x.length; i++) { const v = b0 * (x[i] + pp) + b1 * p - a1 * o - a2 * oo; pp = p; p = x[i]; oo = o; o = v; y[i] = v; }
    x = y;
  }
  return x;
}
/** The sound read at a place that swings: vibrato, and voices that are not quite together. */
function swung(x, late, deep, hz, phase = 0) {
  return x.map((_, i) => {
    const p = i - late - deep * (1 + Math.sin(2 * Math.PI * hz * i / 24000 + phase)), k = Math.floor(p), f = p - k;
    return k < 0 ? 0 : x[k] * (1 - f) + (x[k + 1] ?? 0) * f;
  });
}
const FX = ["crowd", "shake", "wobble", "mask", "rough", "noise", "phone", "muffle"];
/** All that is done to the voice itself, before the room it is in. */
function treated(x, s) {
  const on = k => s[k] / 100;
  if (s.crowd) {
    const all = x.slice();
    [[260, 60, .7], [520, 75, .9], [840, 90, .6], [1150, 70, 1.1], [1500, 95, .8]].forEach(([late, deep, hz], n) => { const y = swung(x, late, deep, hz, n * 1.3); for (let i = 0; i < x.length; i++) all[i] += y[i] * on("crowd"); });
    x = all;
  }
  if (s.shake) { const k = on("shake"); x = swung(x, 0, 34 * k, 6.1).map((v, i) => v * (1 - .38 * k * (1 + Math.sin(2 * Math.PI * 6.1 * i / 24000 + 1)))); }
  if (s.wobble) x = swung(swung(x, 0, 520 * on("wobble"), .75), 0, 130 * on("wobble"), 1.9);
  if (s.mask) x = masked(x, on("mask"));
  if (s.rough) { const g = (1 + 24 * on("rough")) * .15 / (power(x) || 1); x = x.map(v => Math.tanh(v * g)); }
  if (s.noise) {
    const loud = power(x) * .55 * on("noise");
    let hold = 0;
    x = x.map(v => { if (Math.random() < .0006) hold = (Math.random() - .5) * 14; hold *= .8; return v + loud * ((Math.random() - .5) * 2 + hold); });
  }
  if (s.phone) x = passed(passed(x, 60 + 440 * on("phone"), true), 8000 * (2600 / 8000) ** on("phone"));
  if (s.muffle) x = passed(x, 7000 * (330 / 7000) ** on("muffle"));
  return x;
}
/** One breath through a mask, in and out: 2.6 seconds. */
function breathed(loud) {
  const n = 62400, x = new Float32Array(n), swell = (t, a, b) => t < a || t > b ? 0 : Math.sin(Math.PI * ((t - a) / (b - a)) ** .7) ** 1.3;
  for (let i = 0; i < n; i++) x[i] = Math.random() * 2 - 1;
  const high = passed(passed(x, 900, true), 3400), deep = passed(passed(x, 250, true), 1100), k = loud / (power(high) || 1), q = loud / (power(deep) || 1);
  return x.map((_, i) => { const t = i / 24000; return high[i] * k * swell(t, .15, 1.1) + deep[i] * q * 1.2 * swell(t, 1.25, 2.5); });
}
/** A hall (reverb) and a mountain (echo), each from 0 to 1; the sound gets longer by what still rings. */
function ringing(x, reverb, echo) {
  const long = x.length + Math.round(24000 * Math.max(reverb && 1 + 4 * reverb, echo && 1 + 3.5 * echo));
  const dry = new Float32Array(long);
  dry.set(x);
  if (echo) for (let d = 10800, i = d; i < long; i++) dry[i] += dry[i - d] * .68 * echo;
  const out = dry.slice();
  if (reverb) {
    const time = .5 + 4 * reverb, wet = new Float32Array(long);
    for (const n of [911, 971, 1043, 1109, 1163, 1217, 1277, 1319]) {
      const line = new Float32Array(n), g = 10 ** (-3 * n / (time * 24000));
      let soft = 0;
      for (let i = 0, k = 0; i < long; i++) { const y = line[k]; soft += .62 * (y - soft); line[k] = dry[i] + soft * g; wet[i] += y / 8; if (++k === n) k = 0; }
    }
    for (const n of [307, 241, 187, 127]) {
      const line = new Float32Array(n);
      for (let i = 0, k = 0; i < long; i++) { const y = line[k], v = wet[i] + y * .5; line[k] = v; wet[i] = y - v * .5; if (++k === n) k = 0; }
    }
    // as loud as the voice, then mixed; a little later than the voice, so that the words stay clear
    const much = reverb * .62 * power(dry) / (power(wet) || 1), late = 720;
    for (let i = late; i < long; i++) out[i] += wet[i - late] * much;
  }
  let end = long;
  while (end > x.length && Math.abs(out[end - 1]) < .003) end--;
  for (let i = 0, n = Math.min(2400, end); i < n; i++) out[end - 1 - i] *= i / n;
  return out.subarray(0, end);
}
/** As loud as it was before, and never above the top. */
function even(x, was) {
  const g = was / (power(x) || 1);
  return x.map(v => { const y = v * g, a = Math.abs(y); return a < .7 ? y : Math.sign(y) * (.7 + .28 * Math.tanh((a - .7) / .28)); });
}
/** The present text in voice v: { url, pcm, took, words, body: samples without what rings on after the last word }. */
async function sound(v) {
  const t = text(), now = { ...set }, h = how(now), k = [v, ...Object.values(now), t].join("|");
  // a slider makes many sounds: only the last ones are kept
  if (made.size > 40) for (const [old, s] of made) { if (made.size <= 30) break; made.delete(old); s.then(x => { if (x !== shown) URL.revokeObjectURL(x.url); }, () => {}); }
  if (!made.has(k)) made.set(k, (async () => {
    engine ??= load().catch(e => { engine = null; throw e; });
    const e = await engine;
    if (REF[v]) say(`${button(v).dataset.name}を読み込んでいます`);
    const other = REF[v] && await (refs[v] ??= REF[v]().catch(x => { delete refs[v]; throw x; }));
    const file = other || v === "standard" ? null : await bytes(`voice-${v}.lzma`);
    say("合成しています");
    await new Promise(r => setTimeout(r));
    // no waiting from here on: the engine holds one voice at a time
    if (!other) e.openVoice(file);
    const list = [], said = [], start = performance.now();
    let begin = 0;
    for (const s of e.sentences(t)) {
      const got = other ? { pcm: other(s, h) } : e.say(s, h);
      let { pcm } = got;
      if (now.low && pcm.length) {
        // the same words an octave lower: the times are the same, since only the pitch differs
        const deep = { ...h, pitch: h.pitch - 12 }, under = other ? other(s, deep) : e.say(s, deep).pcm, was = power(pcm), k = now.low / 100;
        pcm = even(pcm.map((x, i) => x + (under[i] ?? 0) * k), was);
      }
      if (other && (h.timbre || h.volume !== 1)) pcm = e.form(pcm, h.timbre, h.volume);
      if (!pcm.length) continue;
      let rest = new Float32Array(Math.round(now.gap * 24000));
      if (now.breath) rest = joined([rest.subarray(0, rest.length >> 1), breathed(power(pcm) * .9 * now.breath / 100), rest.subarray(rest.length >> 1)]);
      list.push(pcm, rest);
      said.push({ s, begin, length: pcm.length, ...got });
      begin += pcm.length + rest.length;
    }
    if (!list.length) throw new Error("unreadable");
    if (!now.breath) list.pop();   // the last breath is heard
    let pcm = joined(list);
    const body = pcm.length, was = power(pcm);
    if (FX.some(k => now[k])) pcm = even(treated(pcm, now), was);
    if (now.reverb || now.echo) { const wet = ringing(pcm, now.reverb / 100, now.echo / 100); pcm = even(wet, was * Math.sqrt(body / wet.length)); }
    const took = (performance.now() - start) / 1000;
    // the other engines do not say when they speak what: kome.tts, which learnt from the same voice, tells it
    if (other) { e.openVoice(); for (const x of said) { const { text, moras } = e.say(x.s, h); Object.assign(x, { text, moras }); } }
    let words = [];
    try { words = spoken(t, said); } catch (x) { console.error(x); }
    return { url: URL.createObjectURL(wav([pcm])), pcm, took, words, body };
  })().catch(e => { made.delete(k); throw e; }));
  return made.get(k);
}

function draw() {
  mark();
  const r = devicePixelRatio || 1, w = wave.clientWidth, h = wave.clientHeight, c = wave.getContext("2d"), at = place();
  if (wave.width !== Math.round(w * r)) { wave.width = Math.round(w * r); wave.height = Math.round(h * r); }
  c.setTransform(r, 0, 0, r, 0, 0);
  c.clearRect(0, 0, w, h);
  const n = Math.floor(w / 5), p = shown?.pcm;
  for (let i = 0; i < n; i++) {
    let top = 0;
    if (p) for (let j = Math.floor(i / n * p.length), e = Math.floor((i + 1) / n * p.length); j < e; j += 7) top = Math.max(top, Math.abs(p[j]));
    const y = Math.max(3, top * h * .98);
    c.fillStyle = p && i / n < at ? "#f2c14e" : p ? "#a9c4b6" : "#4f7a65";
    c.fillRect(i * 5, (h - y) / 2, 3, y);
  }
  let m = 0;
  if (p && !audio.paused && at > 0) { const k = Math.floor(at * p.length); for (let j = Math.max(0, k - 600); j < Math.min(p.length, k + 600); j += 5) m = Math.max(m, Math.abs(p[j])); }
  m = Math.min(1, m * 1.3).toFixed(2);
  $("kome").style.setProperty("--m", m);
  tile?.style.setProperty("--m", m);
  for (const b of rows) b.style.setProperty("--m", b.dataset.voice === voice ? m : 0);   // the grain on the chosen button talks too
  wave.setAttribute("aria-valuenow", Math.round(at * 100));
}
const place = () => shown && audio.src === shown.url && audio.duration > 0 ? Math.min(1, audio.currentTime / audio.duration) : 0;
/** The word being spoken gets a background: in a copy of the text that lies behind the field. */
let marked = null, tile = null;
function mark() {
  const on = shown && !audio.paused && audio.src === shown.url, t = audio.currentTime * 24000, w = on ? shown.words.filter(w => w.from <= t).pop() ?? null : null;
  if (w === marked) return;
  marked = w;
  const box = $("text"), back = $("back");
  if (!w) { back.replaceChildren(); return; }
  const lead = box.value.length - box.value.trimStart().length, m = document.createElement("mark");
  m.textContent = box.value.slice(lead + w.start, lead + w.end);
  back.style.width = box.clientWidth + "px";   // without the scroll bar
  back.replaceChildren(box.value.slice(0, lead + w.start), m, box.value.slice(lead + w.end) + "\n");
  // a long text follows the voice
  if (box.scrollHeight > box.clientHeight + 2) {
    const top = m.offsetTop, low = top + m.offsetHeight;
    if (top < box.scrollTop || low > box.scrollTop + box.clientHeight) box.scrollTop = top - box.clientHeight / 3;
  }
  back.scrollTop = box.scrollTop;
}
$("text").onscroll = () => { $("back").scrollTop = $("text").scrollTop; };
let frame = 0;
const run = () => { draw(); frame = audio.paused ? 0 : requestAnimationFrame(run); };
function face() { $("go").textContent = playing() ? "停止" : "再生"; }
function choose(v) { voice = v; for (const b of rows) b.setAttribute("aria-pressed", b.dataset.voice === v); }
function stop() { turn++; busy = false; queue = []; round = null; audio.pause(); face(); }

/** Plays the chosen voice from a place between 0 and 1; "here": where the present sound is when the new one is ready. */
async function play(from = 0) {
  const mine = ++turn, v = voice;
  if (!text()) { say("テキストを入力してください。"); $("text").focus(); return; }
  // opened inside the press, or iPhones stay silent after the download
  if (!audio.src) { audio.src = SILENT; audio.play().catch(() => {}); }
  busy = true;
  face();
  try {
    const s = await sound(v);
    if (mine !== turn) return;
    // the ringing after the end differs: the place is counted in the words
    if (from === "here") from = shown && audio.src === shown.url ? Math.min(.999, audio.currentTime * 24000 / shown.body * s.body / s.pcm.length) : 0;
    audio.src = s.url;
    await new Promise((r, no) => { audio.onloadedmetadata = r; audio.onerror = no; });
    if (mine !== turn) return;
    shown = s;
    if (from) audio.currentTime = from * audio.duration;
    await audio.play();
    if (mine !== turn) return;
    busy = false;
    say(`${button(v).dataset.name}で、${(s.pcm.length / 24000).toFixed(1)}秒の音声を${s.took.toFixed(2)}秒で合成しました。`);
    if (!frame) run();
  } catch (e) {
    if (mine !== turn) return;
    console.error(e);
    busy = false;
    queue = [];
    say(e.message === "unreadable" ? "このテキストは読み上げできません。" : "再生できませんでした。通信状況を確認して、もう一度お試しください。");
  }
  face();
}
for (const b of rows) b.onclick = () => { const at = playing() ? place() : 0; queue = []; round = null; choose(b.dataset.voice); play(at); };
$("go").onclick = () => { if (playing()) { stop(); say("停止しました。"); } else play(place() < .99 ? place() : 0); };
$("all").onclick = () => { round = rows.map(b => b.dataset.voice); queue = [...round]; choose(queue.shift()); play(); };
$("loop").onclick = () => { loop = !loop; $("loop").setAttribute("aria-pressed", loop); say(loop ? "ループ再生：オン（停止するまで繰り返します）" : "ループ再生：オフ"); };

// ---- presets and settings
let later = 0;
const dials = [...document.querySelectorAll("#tune input[type=range]")];
const list = () => [...PRESETS, ...own], chosen = () => list().find(p => same(p.set, set));
try { own = (JSON.parse(localStorage.getItem("kome-tts-presets")) ?? []).map(p => ({ name: String(p.name), set: { ...PLAIN, ...p.set } })).filter(p => dials.every(d => p.set[d.dataset.set] >= +d.min && p.set[d.dataset.set] <= +d.max)); } catch { own = []; }
function options() {
  const group = (name, l, from) => { const g = document.createElement("optgroup"); g.label = name; l.forEach((p, i) => g.append(new Option(p.name, from + i))); return g; };
  $("preset").replaceChildren(...Object.keys(GROUPS).map(g => group(g, PRESETS.filter(p => p.group === g), PRESETS.findIndex(p => p.group === g))), ...own.length ? [group("保存した設定", own, PRESETS.length)] : [], new Option("調整中", "", false, false));
  // the same as pictures: a press plays it, another one stops it
  const part = (name, l, mine) => {
    const box = document.createElement("div"), h = document.createElement("h3");
    h.textContent = name;
    box.className = "tiles";
    box.setAttribute("role", "group");
    box.setAttribute("aria-label", name);
    box.append(...l.map((p, i) => {
      const b = document.createElement("button"), n = document.createElement("span");
      b.type = "button";
      b.innerHTML = picture(p.name, mine ? i : -1);
      n.textContent = p.name.replace(/(.)(（|低い声$|ロボット$)/, "$1\n$2");
      b.append(n);
      b.preset = p;
      b.onclick = () => {
        if (playing() && chosen() === p) { stop(); say("停止しました。"); return; }
        clearTimeout(later);
        queue = []; round = null;
        set = { ...p.set };
        show();
        play();
      };
      return b;
    }));
    return [h, box];
  };
  $("gallery").replaceChildren(...Object.keys(GROUPS).flatMap(g => part(g, PRESETS.filter(p => p.group === g))), ...own.length ? part("保存した設定", own, true) : []);
}
/** The presets as a list or as pictures. */
function view(v, keep) {
  $("gallery").hidden = v !== "icons";
  $("preset").hidden = v === "icons";
  for (const b of document.querySelectorAll("[data-view]")) b.setAttribute("aria-pressed", b.dataset.view === v);
  if (keep) try { localStorage.setItem("kome-tts-view", v); } catch { /* for this visit only */ }
}
for (const b of document.querySelectorAll("[data-view]")) b.onclick = () => view(b.dataset.view, true);
{ let v; try { v = localStorage.getItem("kome-tts-view"); } catch { /* the list */ } view(v === "icons" ? v : "list"); }
function show() {
  for (const d of dials) { const v = set[d.dataset.set]; d.value = v; $(d.id + "-v").textContent = d.dataset.set === "gap" ? v.toFixed(1) + "秒" : v + "%"; }
  $("flat").checked = set.flat;
  $("t-accent").disabled = set.flat;
  const c = chosen();
  $("preset").value = c ? list().indexOf(c) : "";
  $("preset").lastElementChild.hidden = !!c;
  $("remove").hidden = !own.includes(c);
  $("plain").disabled = same(set, PLAIN);
  tile?.style.setProperty("--m", 0);
  tile = null;
  for (const b of $("gallery").querySelectorAll("button")) { const on = b.preset === c; b.setAttribute("aria-pressed", on); if (on) tile = b; }
}
/** New settings: what is sounding goes on in the new way from the same place. */
function change(s, wait = 0) {
  set = { ...PLAIN, ...s };
  show();
  clearTimeout(later);
  if (playing()) later = setTimeout(() => { if (playing()) play("here"); }, wait);
}
function keep() { try { localStorage.setItem("kome-tts-presets", JSON.stringify(own)); return true; } catch { return false; } }
$("preset").onchange = () => { const p = list()[$("preset").value]; if (p) { change(p.set); if (!playing() && text()) play(); } };
for (const d of dials) d.oninput = () => change({ ...set, [d.dataset.set]: +d.value }, 120);
$("flat").onchange = () => change({ ...set, flat: $("flat").checked });
$("plain").onclick = () => change(PLAIN);
$("adjust").onclick = () => { const open = $("tune").hidden; $("tune").hidden = !open; $("adjust").setAttribute("aria-expanded", open); };
$("keep").onsubmit = e => {
  e.preventDefault();
  const name = $("keep-name").value.trim();
  if (!name) { $("keep-name").focus(); return; }
  if (PRESETS.some(p => p.name === name)) { say("その名前は最初からあるプリセットが使っています。別の名前にしてください。"); return; }
  own = [...own.filter(p => p.name !== name), { name, set: { ...set } }];
  const kept = keep();
  $("keep-name").value = "";
  options(); show();
  $("preset").value = PRESETS.length + own.length - 1;
  $("remove").hidden = false;
  say(kept ? `「${name}」をこのブラウザに保存しました。` : "このブラウザには保存できないため、ページを閉じると消えます。");
};
$("remove").onclick = () => { const p = list()[$("preset").value]; own = own.filter(x => x !== p); keep(); options(); show(); say(`「${p.name}」を削除しました。`); };
options(); show();
try { if (localStorage.getItem("kome-tts-kind") === "mp3") $("kind").value = "mp3"; } catch { /* WAV */ }
const kind = () => { $("save").textContent = $("kind").value.toUpperCase() + "で保存"; };
$("kind").onchange = () => { kind(); try { localStorage.setItem("kome-tts-kind", $("kind").value); } catch { /* for this visit only */ } };
kind();
$("save").onclick = async () => {
  if (!text()) { say("テキストを入力してください。"); return; }
  const v = voice, kind = $("kind").value;
  try {
    const { pcm } = await sound(v), a = document.createElement("a");
    const file = kind === "mp3" ? await mp3(pcm) : wav([pcm]);
    a.href = URL.createObjectURL(file);
    a.download = `kome-tts-${v}.${kind}`;
    a.click();
    setTimeout(() => URL.revokeObjectURL(a.href), 60000);
    say(`${kind.toUpperCase()}で保存しました：${button(v).dataset.name}（${Math.max(1, Math.round(file.size / 1000))} KB）`);
  } catch (e) { console.error(e); say("保存できませんでした。もう一度お試しください。"); }
};
audio.onended = () => {
  if (audio.src === SILENT) return;
  if (queue.length) { choose(queue.shift()); play(); return; }
  audio.currentTime = 0;
  if (loop) {
    // from the beginning again, after the pause that is between two sentences
    const mine = turn;
    busy = true;
    face();
    setTimeout(() => { if (mine !== turn) return; if (round) { queue = [...round]; choose(queue.shift()); } play(); }, Math.max(.3, set.gap) * 1000);
    return;
  }
  round = null;
  say(`${button(voice).dataset.name}の再生が終わりました。`);
  face();
};
function changed() {
  if (playing()) stop();
  shown = null;
  const n = example();
  for (const c of chips) c.setAttribute("aria-pressed", c.dataset.example === n);
  say(engine ? "" : FIRST);
  draw();
}
$("text").oninput = changed;
for (const c of chips) c.onclick = () => { $("text").value = c.dataset.text; changed(); play(); };
const seek = at => { if (!shown || audio.src !== shown.url) return; audio.currentTime = Math.max(0, Math.min(.999, at)) * audio.duration; draw(); };
wave.onpointerdown = e => { const go = x => seek((x.clientX - wave.getBoundingClientRect().left) / wave.clientWidth); go(e); wave.setPointerCapture(e.pointerId); wave.onpointermove = go; };
wave.onpointerup = wave.onpointercancel = () => { wave.onpointermove = null; };
wave.onkeydown = e => { const d = { ArrowRight: .05, ArrowLeft: -.05 }[e.key]; if (d) { e.preventDefault(); seek(place() + d); } };
addEventListener("resize", draw);
{ const n = example(); for (const c of chips) c.setAttribute("aria-pressed", c.dataset.example === n); }
draw();
