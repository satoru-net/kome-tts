// Compares the voices. Every sound is made here, in the browser, when a button is pressed.
import { open } from "./mini.js";
const $ = id => document.getElementById(id), rows = [...document.querySelectorAll("[data-voice]")], chips = [...document.querySelectorAll(".chips button")];
const FILES = [["kome.wasm", 1.0], ["chibi-yomi-int4.gguf", 6.8]];
// how to speak: in percent, 100 is the voice as it is; gap in seconds
const PLAIN = { speed: 100, pitch: 100, accent: 100, timbre: 100, volume: 100, gap: .2, flat: false };
const PRESETS = Object.entries({
  "標準": {}, "ゆっくり": { speed: 75, gap: .5 }, "早口": { speed: 160, gap: .1 },
  "落ち着いた声": { speed: 90, pitch: 80, accent: 80, timbre: 90 },
  "幼い声": { pitch: 112, timbre: 120 }, "感情たっぷり": { speed: 95, accent: 170, gap: .3 },
  "眠そう": { speed: 62, volume: 80, pitch: 88, accent: 45, gap: 1 },
  "小人": { speed: 125, pitch: 150, accent: 120, timbre: 135 }, "大男": { speed: 80, volume: 120, pitch: 58, timbre: 75, gap: .5 },
  "ロボット": { speed: 95, pitch: 90, timbre: 92, gap: .3, flat: true }, "宇宙人": { speed: 110, pitch: 165, timbre: 82, flat: true },
}).map(([name, s]) => ({ name, set: { ...PLAIN, ...s } }));
let set = { ...PLAIN }, own = [];
const same = (a, b) => Object.keys(PLAIN).every(k => a[k] === b[k]), semitones = p => 12 * Math.log2(p / 100);
const how = s => ({ speed: s.speed / 100, pitch: semitones(s.pitch), accent: s.flat ? 0 : s.accent / 100, timbre: semitones(s.timbre), volume: s.volume / 100 });
const audio = new Audio(), wave = $("wave"), made = new Map();
let engine, reader, voice = "16kb", shown = null, busy = false, turn = 0, queue = [];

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
/** The present text in voice v: { url, pcm, took, words }. */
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
      if (other && (h.timbre || h.volume !== 1)) pcm = e.form(pcm, h.timbre, h.volume);
      if (!pcm.length) continue;
      const rest = new Float32Array(Math.round(now.gap * 24000));
      list.push(pcm, rest);
      said.push({ s, begin, length: pcm.length, ...got });
      begin += pcm.length + rest.length;
    }
    const took = (performance.now() - start) / 1000;
    list.pop();
    if (!list.length) throw new Error("unreadable");
    // the other engines do not say when they speak what: kome.tts, which learnt from the same voice, tells it
    if (other) { e.openVoice(); for (const x of said) { const { text, moras } = e.say(x.s, h); Object.assign(x, { text, moras }); } }
    const pcm = joined(list);
    let words = [];
    try { words = spoken(t, said); } catch (x) { console.error(x); }
    return { url: URL.createObjectURL(wav([pcm])), pcm, took, words };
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
  for (const b of rows) b.style.setProperty("--m", b.dataset.voice === voice ? m : 0);   // the grain on the chosen button talks too
  wave.setAttribute("aria-valuenow", Math.round(at * 100));
}
const place = () => shown && audio.src === shown.url && audio.duration > 0 ? Math.min(1, audio.currentTime / audio.duration) : 0;
/** The word being spoken gets a background: in a copy of the text that lies behind the field. */
let marked = null;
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
function stop() { turn++; busy = false; queue = []; audio.pause(); face(); }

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
    if (from === "here") from = place();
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
for (const b of rows) b.onclick = () => { const at = playing() ? place() : 0; queue = []; choose(b.dataset.voice); play(at); };
$("go").onclick = () => { if (playing()) { stop(); say("停止しました。"); } else play(place() < .99 ? place() : 0); };
$("all").onclick = () => { queue = rows.map(b => b.dataset.voice); choose(queue.shift()); play(); };

// ---- presets and settings
const dials = [...document.querySelectorAll("#tune input[type=range]")];
const list = () => [...PRESETS, ...own], chosen = () => list().find(p => same(p.set, set));
try { own = (JSON.parse(localStorage.getItem("kome-tts-presets")) ?? []).map(p => ({ name: String(p.name), set: { ...PLAIN, ...p.set } })).filter(p => dials.every(d => p.set[d.dataset.set] >= +d.min && p.set[d.dataset.set] <= +d.max)); } catch { own = []; }
function options() {
  const group = (name, l, from) => { const g = document.createElement("optgroup"); g.label = name; l.forEach((p, i) => g.append(new Option(p.name, from + i))); return g; };
  $("preset").replaceChildren(group("プリセット", PRESETS, 0), ...own.length ? [group("保存した設定", own, PRESETS.length)] : [], new Option("調整中", "", false, false));
}
function show() {
  for (const d of dials) { const v = set[d.dataset.set]; d.value = v; $(d.id + "-v").textContent = d.dataset.set === "gap" ? v.toFixed(1) + "秒" : v + "%"; }
  $("flat").checked = set.flat;
  $("t-accent").disabled = set.flat;
  const c = chosen();
  $("preset").value = c ? list().indexOf(c) : "";
  $("preset").lastElementChild.hidden = !!c;
  $("remove").hidden = !own.includes(c);
  $("plain").disabled = same(set, PLAIN);
}
let later = 0;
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
