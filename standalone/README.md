# kome-tts 辞書内蔵版

OSの辞書機能を使わず、JavaScript と WebAssembly だけで動作する版です。漢字の読みとアクセントの推定には、[mame-tts](https://github.com/shunmoridev/mame-tts) の mame-yomi をそのまま使用しています。

```sh
node cli.js "今日のお米は、とてもおいしい。" out.wav
```

```js
import { load, wav } from "./index.js";      // ブラウザ、Node.js 共通

const kome = await load();
const pcm = kome.speak("こんにちは。今日はいい天気ですね。");   // Float32Array、24kHz
const bytes = wav(pcm);                       // WAVファイルの中身
kome.say("東雲さんです。", { reading: "シノノメサンデ'ス" });     // 読みを指定
```

| ファイル | 内容 | サイズ |
|---|---|---:|
| `voice-16kb.lzma` | 音響モデル（kome-min.tts） | 15.8 KB |
| `mame-yomi.lzma` | 漢字の読みとアクセント（mame-tts のモデルを可逆圧縮） | 213.1 KB |
| `words.lzma` | 英単語の読み（chibi-yomi の words.tsv を可逆圧縮）。不要なら `load({ words: null })` | 54.4 KB |
| `kome.wasm` | 音声合成エンジン。ソースは `wasm/` | 468 KB |
| `mame-yomi.js`、`matmul.js` | 読みの実行コード（mame-tts、変更なし） | 18.5 KB |

- WebAssembly SIMD に対応したブラウザ、または Node.js が必要です。確認済みの環境は、macOS の Node.js 26 と Chrome です。
- 読みの文正解率は79.6%、アクセント一致率は80.8%です（JSUT 1,000文）。
- 別の大きさの声を使うには、`load({ voice })` に `voice/micro/` のファイルの中身を渡します。
