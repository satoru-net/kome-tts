// Compares the voices. Every sound is made here, in the browser, when a button is pressed.
import { open } from "./mini.js";
// ?new: a voice on trial beside the others
if (new URLSearchParams(location.search).has("new")) document.getElementById("refs").insertAdjacentHTML("afterbegin", '<button type="button" data-voice="16kb-new" data-name="kome.min-tts 改良候補" aria-pressed="false" style="grid-column:1/-1"><b>kome.min-tts 改良候補</b><span>音響モデル 15.8 KB</span></button>');
const $ = id => document.getElementById(id), rows = [...document.querySelectorAll("[data-voice]")], chips = [...document.querySelectorAll(".chips button")];
const FILES = [["kome.wasm", 1.1], ["chibi-yomi-int4.gguf", 6.8]];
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
const SILENT = URL.createObjectURL(wav([new Float32Array(240)]));
const FIRST = $("state").textContent;
const text = () => $("text").value.trim(), example = () => chips.find(c => c.dataset.text === text())?.dataset.example;
const button = v => rows.find(b => b.dataset.voice === v), say = t => { $("state").textContent = t; };
const playing = () => busy || (shown && !audio.paused && audio.src !== SILENT);

/** The models kome-tts comes from: their own engines, unchanged, fetched when first chosen. A sentence -> sound. */
const REF = {
  async mame() {
    const { load } = await import("./ref/mame/src/index.js"), m = await load();
    return s => m.speak(s, { voice: "mio" }).audio.map(x => Math.max(-1, Math.min(1, x * 1.6)));   // as loud as kome-tts, which makes the same voice 1.6 times louder
  },
  async chibi() {
    const [tts, yomi, model, words] = await Promise.all([import("./ref/chibi/js/tts.mjs"), import("./ref/chibi/js/yomi.mjs"), bytes("ref/chibi/chibi-tts-int4.gguf"), bytes("ref/chibi/words.tsv")]);
    const c = await tts.load(model, { reader: await yomi.load(reader, { words: new TextDecoder().decode(words) }) });
    return s => c.speak(s, { voice: "mio" }).audio;
  },
}, refs = {};

/** The present text in voice v: { url, pcm, took }. */
async function sound(v) {
  const t = text(), k = v + "|" + t;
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
    const list = [], start = performance.now();
    for (const s of e.sentences(t)) { const pcm = other ? other(s) : e.say(s).pcm; if (pcm.length) list.push(pcm, new Float32Array(4800)); }
    const took = (performance.now() - start) / 1000;
    list.pop();
    if (!list.length) throw new Error("unreadable");
    const pcm = new Float32Array(list.reduce((a, p) => a + p.length, 0));
    let at = 0;
    for (const p of list) { pcm.set(p, at); at += p.length; }
    return { url: URL.createObjectURL(wav([pcm])), pcm, took };
  })().catch(e => { made.delete(k); throw e; }));
  return made.get(k);
}

function draw() {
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
  $("kome").style.setProperty("--m", Math.min(1, m * 1.3).toFixed(2));
  wave.setAttribute("aria-valuenow", Math.round(at * 100));
}
const place = () => shown && audio.src === shown.url && audio.duration > 0 ? Math.min(1, audio.currentTime / audio.duration) : 0;
let frame = 0;
const run = () => { draw(); frame = audio.paused ? 0 : requestAnimationFrame(run); };
function face() { $("go").textContent = playing() ? "停止" : "再生"; }
function choose(v) { voice = v; for (const b of rows) b.setAttribute("aria-pressed", b.dataset.voice === v); }
function stop() { turn++; busy = false; queue = []; audio.pause(); face(); }

/** Plays the chosen voice from a place between 0 and 1. */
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
    audio.src = s.url;
    await new Promise((r, no) => { audio.onloadedmetadata = r; audio.onerror = no; });
    if (mine !== turn) return;
    shown = s;
    audio.playbackRate = +$("speed").value;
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
$("speed").onchange = () => { audio.playbackRate = +$("speed").value; };
$("save").onclick = async () => {
  if (!text()) { say("テキストを入力してください。"); return; }
  const v = voice;
  try {
    const { pcm } = await sound(v), a = document.createElement("a");
    a.href = URL.createObjectURL(wav([pcm]));
    a.download = `kome-tts-${v}.wav`;
    a.click();
    say(`WAVで保存しました：${button(v).dataset.name}`);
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
