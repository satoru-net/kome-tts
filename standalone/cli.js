#!/usr/bin/env node
// node cli.js "テキスト" out.wav [voice-file]
import fs from "node:fs";
import { load, wav } from "./index.js";
const [text, out, voice] = process.argv.slice(2);
if (!text || !out) { console.error('node cli.js "テキスト" out.wav [voice-file]'); process.exit(1); }
const v = await load(voice ? { voice: new Uint8Array(fs.readFileSync(voice)) } : {}), pcm = v.speak(text);
if (!pcm.length) { console.error("読み上げる文がありません"); process.exit(1); }
fs.writeFileSync(out, wav(pcm));
for (const s of v.sentences(text)) console.log(v.reading(s));
console.log(`${out}: ${(pcm.length / 24000).toFixed(1)} s`);
