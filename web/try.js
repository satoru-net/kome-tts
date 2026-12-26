// The "try it" part of the page: nothing is loaded before the button is pressed.
import { open } from "./mini.js";
const $ = id => document.getElementById(id);
const FILES = [["jmini.wasm", 1.1], ["chibi-yomi-int4.gguf", 6.8]];
let voice, ctx, playing = [];

async function load(show) {
  const total = FILES.reduce((a, f) => a + f[1], 0);
  let got = 0;
  const parts = await Promise.all(FILES.map(async ([f]) => {
    const r = await fetch(f);
    if (!r.ok) throw new Error(f + " " + r.status);
    const chunks = [];
    for (const rd = r.body.getReader(); ;) {
      const { done, value } = await rd.read();
      if (done) break;
      chunks.push(value);
      got += value.length / 1e6;
      show(`読み込み中 ${Math.min(got, total).toFixed(1)} / ${total.toFixed(1)} MB`);
    }
    return new Uint8Array(await new Blob(chunks).arrayBuffer());
  }));
  const v = await open(parts[0]);
  v.openReader(parts[1]);
  return v;
}

const stop = () => { playing.forEach(s => { s.onended = null; s.stop(); }); playing = []; };
const pause = () => new Promise(r => setTimeout(r));

$("go").onclick = async () => {
  const text = $("text").value.trim();
  if (!text) { $("state").textContent = "読む文を入れてください。"; return; }
  // the sound must be opened inside the press, or iPhones stay silent
  ctx ??= new AudioContext();
  ctx.resume();
  stop();
  $("go").disabled = true;
  try {
    voice ??= await load(s => $("state").textContent = s);
    let at = 0, sound = 0, work = 0;
    for (const s of voice.sentences(text)) {
      $("state").textContent = "声を作っています";
      await pause();
      const t = performance.now(), { pcm } = voice.say(s);
      work += (performance.now() - t) / 1000;
      if (!pcm.length) continue;
      const b = ctx.createBuffer(1, pcm.length, voice.sampleRate);
      b.copyToChannel(pcm, 0);
      const n = ctx.createBufferSource();
      n.buffer = b;
      n.connect(ctx.destination);
      at = Math.max(at, ctx.currentTime + 0.05);
      n.start(at);
      at += b.duration + 0.2;
      sound += b.duration;
      playing.push(n);
    }
    $("state").textContent = sound ? `${sound.toFixed(1)}秒の声を${work.toFixed(2)}秒で作りました。` : "この文は読めませんでした。";
  } catch (e) {
    console.error(e);
    $("state").textContent = "読み込めませんでした。通信を確かめて、もう一度押してください。";
  }
  $("go").disabled = false;
};
$("stop").onclick = stop;
$("go").disabled = false;
