# kome-tts

**音響モデル15.8KBから動作する、日本語専用の軽量音声合成（TTS）エンジン**（試作版）。

漢字の読みにはOS標準の辞書機能を利用し、アクセントは独自の軽量モデルで推定します。オフラインで動作します。

**[ブラウザで試す](https://git.satoru.net/kome-tts/)** — 入力したテキストをその場で合成し、3つのサイズと、教師モデルの chibi-tts などを聞き比べられます。

**[Macアプリ 軽量TTS-Navi](https://git.satoru.net/kome-tts/app/)** — いろんな軽量TTSの音声合成を試せるアプリです。読みとアクセントのテスト、自分のモデルの採点、青空文庫の読み上げ、WAVとMP3での保存に対応しています（無料、5.0 MB）。[ウェブ版](https://tts-navi.satoru.net/)もあります。

[chibi-tts](https://github.com/simulacra-inc/chibi-tts) をベースにした非公式の派生プロジェクトです。音響モデルの構造には [mame-tts](https://github.com/shunmoridev/mame-tts) のものを使用しています。各作者による公式・公認のものではありません。

名称は「米（こめ）」に由来します。Irodori-TTS、chibi-tts と続く軽量化の系譜に連なる、米粒サイズのTTSを目指しています。

## 特徴

- 音響モデルは15.8KBから58.9KBまでの3サイズ（`kome-min.tts`、`kome-30k.tts`、`kome.tts`）
- 読みとアクセントを含むデータ合計は、kome-min.tts で約141KB、kome.tts で約184KB
- 漢字の読みはOS標準の機能を利用（macOS、iOS、Windows）
- 「橋の端で、箸を」のようなアクセントの違いを再現
- 短い文なら約0.02秒で合成（Mac、kome.tts）
- サンプリング周波数 24kHz、女性音声1種（mio）

### モデルのサイズ

| | 音響モデル | データ合計 | パラメータ数 |
|---|---:|---:|---:|
| **kome-min.tts** | **15.8 KB** | **140.5 KB** | 約3万 |
| kome-30k.tts | 30.4 KB | 155.1 KB | 約6.5万 |
| **kome.tts** | **58.9 KB** | **183.7 KB** | 約13.6万 |

データ合計には、アクセント推定モデル（113.9 KB、約21万パラメータ）と補正辞書（10.8 KB、Windows用は9.9 KB）を含みます。いずれも可逆圧縮（xz）後のサイズで、プログラム本体は含みません。

音響モデルは3サイズとも、chibi-tts を直接の教師とする知識蒸留で学習しました。日本語の1音声に絞ることで、kome.tts でも58.9 KBに収めています。chibi-tts と同じ80文を合成して比べると、帯域ごとの音量の差は、kome.tts で平均約0.3 dB、kome-30k.tts で約0.2 dB、kome-min.tts で約0.4 dBです。声の高さや響きの再現度は、サイズが大きいほど高くなります。

**kome-min.tts** は、サイズの限界を検証した最小版です。kome.tts に比べて音質はやや劣化しますが、試聴した範囲では、発話内容は問題なく聞き取れます。

## コンセプト

漢字の読みの推定には多くの語彙情報が必要で、モデルを小さくするほど精度が下がります。そこで、読みはOSに内蔵された辞書を利用し、アクセントのみを独自の軽量モデルで推定する構成にしました。

Irodori-TTS から続く軽量化の系譜の中での比較です。

| | データサイズ | パラメータ数 | 読みの文正解率 | アクセント一致率 | 特徴 |
|---|---:|---:|---:|---:|---|
| Irodori-TTS v4.1-Small | 約3.5 GB | 約7.7億 | – | – | 声質の指定、音声クローニング |
| chibi-tts（chibi-yomi を含む） | 約9.9 MB | 約1,480万 | 83.1% | 85.3% | 精度が高い。ブラウザ対応 |
| mame-tts（日本語部分） | 387 KB | 約101万 | 79.6% | 80.8% | 英語対応。ブラウザ、Node.jsで単体動作 |
| **kome.tts** | **184 KB** | 約35万 | 81.7% | 83.9% | 日本語専用。OSの辞書を利用 |
| **kome-min.tts** | **141 KB** | 約24万 | 81.7% | 83.9% | 同上。音質はやや劣化 |

- Irodori-TTS は32ビット浮動小数点の重みと音声コーデックの合計（パラメータ数はコーデックを除く）、chibi-tts は4ビット版、mame-tts と kome-tts は同じ条件で可逆圧縮した値です。圧縮前は、mame-tts の日本語部分が 454.5 KB、kome.tts が 217.6 KB です。
- mame-tts は、英語とランタイムを含めた公開時のサイズが約634 KBです。
- 精度はJSUT 1,000文を同じ評価プログラムで測定し、kome-tts はiPhoneの辞書を使用しました。Irodori-TTS は公開されている指標が異なるため掲載していません。
- kome-tts のサイズには、OSに内蔵された辞書を含みません。

kome-tts は読みの取得機能を備えたOSでのみ動作します。**ブラウザでの利用には chibi-tts や mame-tts が適しています。**

## 系譜

![kome-tts の系譜図](site/lineage.svg)

Irodori-TTS の合成音声から chibi-tts を経て kome-tts に至ります。音響モデルの構造は mame-tts に由来します。アクセント推定モデルは chibi-yomi を教師としています。

図のサイズは、chibi-tts と chibi-yomi が4ビット版、Haqumei が辞書を含む配布パッケージ（macOS版）、mame-tts が英語とランタイムを含む値、kome-tts がデータの合計です。

## アーキテクチャ

1. **読みの取得** — OSのAPIで文を単語に分割し、読みを取得します（macOS・iOSは `CFStringTokenizer`、Windowsは `JapanesePhoneticAnalyzer`）。
2. **読みの補正** — 誤読しやすい単語をOS別の補正辞書で修正し、数字と助数詞をルールベースで処理します。
3. **アクセント推定** — 軽量モデルがアクセント核とアクセント句の境界を推定します。
4. **音響モデル** — 音素の継続長と、約10ミリ秒ごとの135次元の音響特徴量を予測します。
5. **ボコーダー** — 音響特徴量から、信号処理で24kHzの波形を生成します。方式は chibi-tts と同じです。

### モデルの軽量化

| 手法 | 内容 |
|---|---|
| OS標準の辞書の利用 | 読みの推定モデルを持たず、モデルの役割をアクセントに限定。読みの取得機能がない環境向けには、辞書内蔵版を配布 |
| 重み共有 | アクセント推定モデルは1ブロックを6回反復。音響モデルは、エンコーダ1ブロックを4回、デコーダ1ブロックを8回反復 |
| 知識蒸留 | アクセントは chibi-yomi、音響モデルは chibi-tts を教師に学習 |
| 量子化 | 重みの大部分を、アクセント推定モデルは4ビット、音響モデルは3ビットで保持し、量子化を考慮した学習を実施 |
| 可逆圧縮 | 量子化した重みと補正辞書をLZMA2（xz形式）で圧縮。kome.tts は217.6 KB→183.7 KB（約16%減）、kome-min.tts は171.5 KB→140.5 KB（約18%減）。音質は変わらない |

## 辞書内蔵版

Linux、Android、WebアプリなどOSの読み取得機能を利用できない環境や、ほかの環境への移植に向けた版です。漢字の読みとアクセントのモデルを内蔵し、JavaScript と WebAssembly だけで動作します。使い方は [standalone/README.md](standalone/README.md) を参照してください。

| 内容 | サイズ |
|---|---:|
| 音響モデル（kome-min.tts） | 15.8 KB |
| 漢字の読みとアクセント（mame-tts の mame-yomi） | 213.1 KB |
| **合計** | **228.9 KB** |

プログラム本体（約0.48 MB）と、英単語の読み辞書（54.4 KB、省略可能）は合計に含みません。読みの文正解率は79.6%、アクセント一致率は80.8%です（JSUT 1,000文）。macOS の Node.js と Chrome で動作を確認しました。そのほかの環境は未確認です。

## 使い方

Macですぐに使うには、アプリの [軽量TTS-Navi](https://git.satoru.net/kome-tts/app/) をどうぞ。コマンドとiPhone用アプリは、ソースコードからビルドしてください。Rust（1.95で確認）が必要です。

```sh
git clone https://git.satoru.net/kome-tts/source/kome-tts.git ~/kome-tts
cd ~/kome-tts/ios/engine
```

### macOS

Xcode が必要です。1行に1文を入力すると、`01.wav`、`02.wav` … を出力します。

```sh
cargo build --release --target aarch64-apple-darwin
cd .. && mkdir -p out
swiftc -O -import-objc-header App/mini.h App/Mini.swift App/Tables.swift samples/main.swift \
  engine/target/aarch64-apple-darwin/release/libchibi_mini.a -o say
echo '橋の端で、箸を拾った。' | ./say App/Data out
afplay out/01.wav
```

サイズを変えるには、音響モデルのファイルを差し替えます（`voice/micro/` に kome-min.tts の `voice-16kb.lzma` と、kome-30k.tts の `voice-30kb.lzma` があります）。

```sh
cp -r App/Data data-16kb && cp ../voice/micro/voice-16kb.lzma data-16kb/voice.lzma
echo '橋の端で、箸を拾った。' | ./say data-16kb out
```

### iOS

```sh
rustup target add aarch64-apple-ios
cargo build --release --target aarch64-apple-ios
open ../ChibiMini.xcodeproj     # Team と Bundle ID を設定して実行
```

### Windows

macOS上で [llvm-mingw](https://github.com/mstorsjo/llvm-mingw) を使い、単一の実行ファイルをクロスビルドします。

```sh
rustup target add aarch64-pc-windows-gnullvm
CARGO_TARGET_AARCH64_PC_WINDOWS_GNULLVM_LINKER=aarch64-w64-mingw32-clang RUSTFLAGS="-C target-feature=+crt-static" \
  cargo build --release --target aarch64-pc-windows-gnullvm --bin kome-tts
```

```
kome-tts.exe "今日はいい天気ですね。" out.wav
```

### ブラウザ

ブラウザからはOSの読み取得機能を利用できないため、`web/` では読みとアクセントの推定に chibi-yomi（6.8MB）を使用します。

```sh
cd ~/kome-tts/web
rustup target add wasm32-unknown-unknown
RUSTFLAGS="-C target-feature=+simd128" cargo build --release --target wasm32-unknown-unknown
```

## ベンチマーク

### 読みとアクセント

人手で正解を付与したデータで評価しました。kome-tts、chibi-tts、mame-tts は同じ評価プログラムで測定しています。chibi-tts は、chibi-yomi を含む配布版（4ビット）の結果です。結果は音響モデルのサイズに依存しません。

| データセット | kome-tts（iPhone） | kome-tts（Windows） | chibi-tts | mame-tts |
|---|---:|---:|---:|---:|
| JSUT 1,000文：読みの文正解率 | 81.7% | 83.4% | 83.1% | 79.6% |
| JSUT：アクセント一致率 | 83.9% | 未測定 | 85.3% | 80.8% |
| ITA 424文：読みの正解率 | 89.4% | 92.9% | 90.6% | 88.9% |
| JKYB：漢字の読み正解率（補正辞書の作成に使用していない半分） | 97.5% | 97.4% | 97.2%（全体） | 96.9%（全体） |

音声の自然性は未評価です。

### 応答速度

テキストを渡してから、1文すべての音声ができるまでの時間です。

| | 起動 | 短い文（音声約2秒） | 長い文（音声約9.5秒） |
|---|---:|---:|---:|
| kome-min.tts | 9 ms | 16 ms | 71 ms |
| kome-30k.tts | 9 ms | 16 ms | 75 ms |
| kome.tts | 11 ms | 19 ms | 83 ms |
| chibi-tts（参考） | 35 ms | 25 ms | 175 ms |
| mame-tts（参考） | 26 ms | 41 ms（音の出始め 7 ms） | 179 ms（音の出始め 9 ms） |

- M3 Max搭載のMacで、CPUのみを使用し、41回測定した中央値の目安です。読みとアクセントの処理（短い文で約3 ms）を含みます。起動はモデルの読み込みと展開の時間です。
- kome-tts はネイティブ版、chibi-tts（4ビット版、読みの処理を含む）と mame-tts はNode.js版のため、実行環境が異なります。
- mame-tts はストリーミングに対応しており、文の途中から再生を始められます。kome-tts は1文ずつ合成します。
- iPhone 15 Proでは、最初の1文が42 msでした（以前の kome.tts、音響モデル176.2 KBでの測定）。

### 合成速度

Mac（M3 Max）、iPhone 15 Proともに、実時間の約105倍です（以前の kome.tts、音響モデル176.2 KBでの測定）。

## 動作環境

| OS | 状況 |
|---|---|
| macOS | 動作確認済み。1,439文で、読みとアクセントが試作版（Python）と一致 |
| iOS | 動作確認済み（iPhone 15 Pro、iOS 27.2.1）。JSUT、ITAの読みの精度は上表のとおり |
| Windows 11（ARM64） | 動作確認済み（仮想マシン）。確認した7文のうち6文で、音声がmacOS版と完全に一致（以前の kome.tts の音声で確認。残り1文は辞書の違いで「米」の読みが異なったため、補正辞書に追加。追加後の実機確認は未実施） |
| Windows（x64） | 未確認 |

## 制限事項

- 日本語専用です。英単語はアルファベットを1文字ずつ読み上げます（例：TTS → ティーティーエス）。
- 人名、地名、専門用語などは誤読することがあります。
- 文脈によって読みが変わる漢字を誤読することがあります（例：iPhoneで「辛い思い」を「カライ」）。
- 補正辞書はiOS向けに最適化しています。macOSは読みがわずかに異なり、誤読がiOSより増えることがあります。

## ディレクトリ構成

- `ios/` — `App/Mini.swift` が読みの処理、`engine/` がアクセント推定と音響モデルの推論（Rust）。Windows用のプログラムもここに含みます
- `web/` — ブラウザ版
- `chain/` — 読みのルールと補正辞書
- `accent/` — アクセント推定モデルの学習と評価
- `voice/` — `kome-voice.bin` は kome.tts の音響モデル、`chibi-tts-looped-cnn.bin` は mame-tts の音響モデル（変更なし。比較と、初期の学習コードで使用）。`voice/micro/` は、kome-min.tts、kome-30k.tts のモデルと、各サイズの学習コード

学習コードは試作段階のもので、`~/kome-tts` への配置を前提としています。

## ライセンス

[Apache License 2.0](LICENSE)。ベースにしたプロジェクトと変更点は [NOTICE](NOTICE) に記載しています。

### 音声モデルの学習データ

本モデルの音声は、特定の人物の録音ではなく、AIによる合成音声を学習データとしています。chibi-tts の作者が、テキストで声質を指定して [Irodori-TTS v4.1-Small](https://huggingface.co/Aratako/Irodori-TTS-v4.1-Small)（MIT）で生成した音声が元になっています。

mame-tts の README によると、Irodori-TTS の学習に使用された音声データの内訳は公開されていません。商用利用の際は、この点も考慮のうえ、利用者ご自身で判断してください。

### 利用上の注意

- 本人の同意なく、実在の人物の声を模倣したり、なりすましに利用したりしないでください。
- ディープフェイクなど人を欺く目的や、偽情報の拡散を目的とした音声の生成には利用しないでください。
- 生成された音声が、意図せず実在の人物の声に類似する可能性があります。

Irodori-TTS と mame-tts の利用方針に沿ったお願いであり、ライセンスに条件を追加するものではありません。

## 謝辞

本プロジェクトは、以下のプロジェクトの成果を利用・参照しています。

- [tiny-voca](https://github.com/n4ze3m/tiny-voca)（Muhammed Nazeem、Apache-2.0）— chibi-tts の出発点となった英語TTS
- [Irodori-TTS](https://huggingface.co/Aratako/Irodori-TTS-v4.1-Small)（Aratako、MIT）— chibi-tts の学習データに使用された日本語の合成音声
- [chibi-tts](https://github.com/simulacra-inc/chibi-tts)（simulacra-inc、Apache-2.0）— 音響モデルの教師モデルとボコーダー
- [chibi-yomi](https://github.com/simulacra-inc/chibi-yomi)（simulacra-inc、Apache-2.0）— アクセント推定モデルの教師モデル、補正辞書の参照データ、ブラウザ版のG2P
- [chibi-runtime](https://github.com/simulacra-inc/chibi-runtime)（simulacra-inc、Apache-2.0）— テキスト処理と、ブラウザ版での chibi-yomi の推論
- [Haqumei](https://github.com/o24s/haqumei)（o24s、Apache-2.0）— chibi-tts の学習データの読みとアクセント
- [mame-tts](https://github.com/shunmoridev/mame-tts)（shunmoridev、Apache-2.0）— 音響モデルの構造と学習コードの一部、辞書内蔵版の読み
- [Kokoro-82M](https://huggingface.co/hexgrad/Kokoro-82M)（hexgrad、Apache-2.0）— mame-tts の音響モデルに含まれる英語音声の教師モデル（kome-tts では未使用）

評価と学習には、以下のデータを使用しています。データ本体は含みません。

- [JSUT](https://sites.google.com/site/shinnosuketakamichi/publication/jsut) — 読みとアクセントの評価
- [ITAコーパス](https://github.com/mmorise/ita-corpus) — 読みの評価
- [JKYB](https://github.com/sbintuitions/Joyo-Kanji-Yomi-Benchmark) — 漢字の読みの評価と、補正辞書の作成（半分ずつ使用）
- [日本語版ウィキペディア](https://ja.wikipedia.org/) — 補正辞書の作成、アクセント推定モデルと音響モデルの学習
- [chibi-tts の例文集](https://github.com/simulacra-inc/chibi-tts/tree/main/src/chibi_tts/corpus)（CC0）— アクセント推定モデルと音響モデルの学習

各プロジェクトの開発者に感謝します。

詳細なクレジットと変更点は [NOTICE](NOTICE) に記載しています。
