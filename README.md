# kome-tts

**米粒サイズの日本語音声合成。約301KBのデータで話します**（試作）。

漢字の読みはOSの標準機能の辞書を利用します。アクセントは自作の小さなモデル、声は [mame-tts](https://github.com/shunmoridev/mame-tts) のモデルです。端末の中だけで動き、通信はしません。

mame-tts と chibi-tts をもとにした非公式の派生版です。どちらの作者が作ったものでも、公認のものでもありません。

名前は「米（こめ）」から。Irodori-TTS（彩り）、chibi-tts（ちび）、mame-tts（豆）と続いてきた小さな声の、次の一粒です。以前の名前は jmini-tts です。

**[音声サンプルを聞く](https://git.satoru.net/kome-tts/)**

## 特徴

- データは合計で約301KB
- 漢字の読みは、OSに初めから入っている機能を利用（macOS、iOS、Windows）
- 「橋の端で、箸を」のようなアクセントの違いを言い分ける
- 文字から声まで、1秒の声を約0.01秒で作る（Macで測定）
- 実行時の通信なし
- 24kHz、女性の声（mio）1つ

### 大きさ

| 部分 | 内容 | パラメータ | 大きさ | 圧縮前 |
|---|---|---:|---:|---:|
| 漢字の読み | OSの標準機能の辞書 | – | 0 | 0 |
| 読みの補正 | OSが間違えやすい語の表 | – | 10.8 KB | 30.8 KB |
| アクセント | 自作 | 約21万 | 113.9 KB | 123.0 KB |
| 声 | mame-tts の chibi-tts-looped-cnn | 約38万 | 176.2 KB | 201.7 KB |
| **データの合計** | | | **300.9 KB** | |

圧縮はxz（可逆）で、声は1音も変わりません。補正表はiPhone・Mac用の大きさで、Windows用は9.9KBです。

プログラム本体は別です。データと合わせて1つのファイルにすると、Windows（ARM）版で約1.01MBになります。

### 極小版（実験）

声をどこまで小さくできるかの実験です。日本語と mio の声だけにしぼり、標準の声をお手本に学習し直しました。音は少し落ちますが、聞いて確かめた範囲では、言葉は聞き取れます。

| | 標準 | 極小 30KB | 極小 16KB |
|---|---:|---:|---:|
| 声 | 176.2 KB | 30.4 KB | **15.8 KB** |
| データの合計 | 300.9 KB | 155.1 KB | **140.6 KB** |
| 声のモデルの数値 | 約38万個 | 約6.5万個 | 約3万個 |

- 層を1つに減らし、読む側で4回、声の側で8回くり返して使う
- 数値のほとんどを3ビット（8段階）で持つ
- 学習は、Macで1万歩ずつ

声のファイルを差し替えると使えます（下の「Mac」の手順のあと）。

```sh
cp -r App/Data data-16kb && cp ../voice/micro/voice-16kb.lzma data-16kb/voice.lzma
echo '橋の端で、箸を拾った。' | ./say data-16kb out
```

## 考え方

[chibi-tts](https://github.com/simulacra-inc/chibi-tts) をもっと小さくできないか、から始めた試作です。はじめは声も自分で小さくしていましたが（[chibi-mini-tts](https://git.satoru.net/chibi-mini-tts/source/)、約946KB）、それよりずっと小さい mame-tts が公開されました。そこで、声は mame-tts のものを使わせてもらい、読みとアクセントの部分をさらに小さくしました。

漢字の読みは、覚える量が多く、小さくするほど間違いが増えます。OSには初めから大きな辞書が入っているので、そこは自分で持たないことにしました。

日本語の部分だけを、同じ条件で比べるとこうなります。

| | kome-tts | mame-tts（英語を除く） |
|---|---:|---:|
| 声 | 201.7 KB | 201.7 KB（同じもの） |
| 読みとアクセント | 153.8 KB | 252.8 KB |
| **そのままの合計** | **355.6 KB** | **454.5 KB** |
| **同じ方法で圧縮した合計** | **300.9 KB** | **387.0 KB** |

その代わり、kome-tts は漢字の読みの機能があるOSでしか動きません。mame-tts は、読みも英語も自分で持ち、ブラウザとNode.jsだけで動きます。**ブラウザで使うなら mame-tts が向いています。**

## 系譜

```
Irodori-TTS（お手本の声） ─→ chibi-tts
tiny-voca ─→ chibi-tts ─→ chibi-tts-looped-cnn（mame-tts の声）─┐
Haqumei ──→ chibi-yomi ─→ アクセントのモデル（自作） ───────────┼─→ kome-tts
              OSの標準機能の辞書（漢字の読み） ─────────────────┘
```

## 仕組み

1. **読み** … OSの機能で、文を語に切って読みがなを付けます（macOS・iOSは `CFStringTokenizer`、Windowsは `JapanesePhoneticAnalyzer`）。数字と数え方は規則で、間違えやすい語は補正表で直します。補正表はOSごとに別です。
2. **アクセント** … 小さなモデルが「どこで声が下がるか」「どこで区切るか」を決めます。
3. **声** … mame-tts のモデルが、音の長さと、約10ミリ秒ごとの135個の設定値を決めます。
4. **波形** … 設定値から、決まった計算で24kHzの音を作ります。chibi-tts と mame-tts から受け継いだ方式です。

### 小さくした方法

| 方法 | 内容 |
|---|---|
| OSの辞書を利用 | 読みのモデルを持たない。モデルの仕事をアクセントにしぼれる |
| 同じ層の使い回し | アクセントのモデルは、1つの層を6回くり返して使う |
| お手本をまねる学習（蒸留） | chibi-yomi が付けたアクセントをまねる |
| 4ビットの数値 | ほとんどの数値を16段階で持つ。丸めた状態でも学習させる |
| 可逆圧縮 | 数値のかたよりを利用して、さらに約1割縮める |

## 使い方

Rust（1.95で確認）が要ります。

```sh
git clone https://git.satoru.net/kome-tts/source/kome-tts.git ~/kome-tts
cd ~/kome-tts/ios/engine
```

### Mac

Xcode も要ります。1行に1つの文を渡すと、`01.wav`、`02.wav` … ができます。

```sh
cargo build --release --target aarch64-apple-darwin
cd .. && mkdir -p out
swiftc -O -import-objc-header App/mini.h App/Mini.swift App/Tables.swift samples/main.swift \
  engine/target/aarch64-apple-darwin/release/libchibi_mini.a -o say
echo '橋の端で、箸を拾った。' | ./say App/Data out
afplay out/01.wav
```

### iPhone

```sh
rustup target add aarch64-apple-ios
cargo build --release --target aarch64-apple-ios
open ../ChibiMini.xcodeproj     # 自分のチームとBundle IDを選んで実行
```

### Windows

Macで [llvm-mingw](https://github.com/mstorsjo/llvm-mingw) を使って、1つの実行ファイルを作ります。

```sh
rustup target add aarch64-pc-windows-gnullvm
CARGO_TARGET_AARCH64_PC_WINDOWS_GNULLVM_LINKER=aarch64-w64-mingw32-clang RUSTFLAGS="-C target-feature=+crt-static" \
  cargo build --release --target aarch64-pc-windows-gnullvm --bin kome-tts
```

```
kome-tts.exe "今日はいい天気ですね。" out.wav
```

### ブラウザ

ブラウザのプログラムからは、OSの漢字の読みの機能を呼べません。`web/` の版は、漢字の読みに chibi-yomi（6.8MB）を足して動かします。

```sh
cd ~/kome-tts/web
rustup target add wasm32-unknown-unknown
RUSTFLAGS="-C target-feature=+simd128" cargo build --release --target wasm32-unknown-unknown
```

## 測定結果

### 読みとアクセント

人が正解を付けた文での結果です。kome-tts と mame-tts は、こちらの同じ採点プログラムで測りました。

| テスト | kome-tts（iPhoneの読み） | kome-tts（Windowsの読み） | mame-tts |
|---|---:|---:|---:|
| JSUT 1,000文：読みが一致した文 | 817 | 834 | 796 |
| JSUT：アクセント型の一致 | 83.9% | 未測定 | 80.8% |
| ITA 424文：読みの一致 | 89.4% | 92.9% | 88.9% |
| JKYB 漢字の読み（補正表作りに使っていない半分） | 97.5% | 97.4% | 96.9%（全体） |

アクセントのモデルの答えが、お手本（chibi-yomi）と一致した拍の割合は、iPhoneの区切り方で97.7%、Windowsの区切り方で97.3%です。

### 速さ

Mac（Apple Silicon）で、48.1秒の声を0.46秒で作れました（実時間の約105倍）。読みにかかる時間は1文あたり約3ミリ秒です。

### 動作の確認

| OS | 状況 |
|---|---|
| macOS | 確認済み。1,439文で、読みとアクセントがPythonの試作と一致 |
| iOS | 読みは前の版で確認済み。この版の声は、まだiPhoneで確かめていない |
| Windows 11（ARM版） | 読みは前の版で確認済み。この版の実行ファイルは作れたが、まだ動かしていない |
| Windows（Intel・AMD） | 未確認 |

## 制限

- 日本語だけです。英単語は1文字ずつ読みます（例：TTS → ティーティーエス）。
- 人名、地名、めずらしい語は、読みを間違えることがあります。
- 前後で読みが変わる字を間違えることがあります（例：iPhoneで「辛い思い」を「カライ」）。
- 補正表はiOSの読みに合わせてあります。macOSは読みが少し違うため、間違いがiOSより増えることがあります。
- 使う声は1つ（mio）です。

## フォルダ

- `ios/` … `App/Mini.swift` が読み、`engine/` がアクセントと声（Rust）。Windows用のプログラムもここ
- `web/` … ブラウザ版
- `chain/` … 読みの規則と補正表
- `accent/` … アクセントのモデルの学習と採点
- `voice/` … mame-tts の声のモデル（変更なし）。`voice/micro/` は極小版の声と学習プログラム

学習用のプログラムは試作のままで、`~/kome-tts` に置く前提です。学習と評価に使った文は含めていません。

## 関連するもの

- [mame-tts](https://github.com/shunmoridev/mame-tts) … 日本語と英語。声はここから
- [chibi-tts](https://github.com/simulacra-inc/chibi-tts)、[chibi-yomi](https://github.com/simulacra-inc/chibi-yomi) … 声の元の設計と、アクセントのお手本
- [chibi-mini-tts](https://git.satoru.net/chibi-mini-tts/source/) … この試作の前の版

## ライセンス

[Apache License 2.0](LICENSE)。もとになったものと、変えた点は [NOTICE](NOTICE) にあります。

### 声の出所

声は、chibi-tts をお手本に mame-tts の作者が学習させたものです。chibi-tts の日本語の声は、[Irodori-TTS](https://huggingface.co/Aratako/Irodori-TTS-v4.1-Small)（MIT）の合成音声で学習しています。mame-tts の説明によると、Irodori-TTS の学習元の音声の内訳は公開されていません。商用で使うときは、この点も考えて、ご自身で判断してください。

特定の人の声を録音したものではなく、chibi-tts の作者が、文章で特徴を指定して Irodori-TTS に作らせた合成音声がお手本です。

### 使うときのお願い

- 本人の同意なく、実在の人の声をまねたり、なりすましたりしないでください。
- 人をだますための音声や、偽の情報を広める音声を作らないでください。
- 作った声が、偶然、実在の人の声に似ることがあります。

もとの Irodori-TTS と mame-tts の方針に沿ったお願いです。ライセンスに条件を足すものではありません。

## 謝辞

本プロジェクトは、以下のプロジェクトの成果を利用・参照しています。

- [tiny-voca](https://github.com/n4ze3m/tiny-voca)（Muhammed Nazeem、Apache-2.0）— chibi-tts の出発点となった英語TTS
- [Irodori-TTS](https://huggingface.co/Aratako/Irodori-TTS-v4.1-Small)（Aratako、MIT）— chibi-tts の学習に使われた日本語の合成音声
- [chibi-tts](https://github.com/simulacra-inc/chibi-tts)（simulacra-inc、Apache-2.0）— mame-tts の声のお手本と、音の波を作る方式
- [chibi-yomi](https://github.com/simulacra-inc/chibi-yomi)（simulacra-inc、Apache-2.0）— アクセントのモデルと補正表のお手本。ブラウザ版の読み
- [chibi-runtime](https://github.com/simulacra-inc/chibi-runtime)（simulacra-inc、Apache-2.0）— 文字の処理と、ブラウザ版で chibi-yomi を動かす部分
- [Haqumei](https://github.com/o24s/haqumei)（o24s、Apache-2.0）— chibi-tts の学習に使われた読みとアクセント
- [mame-tts](https://github.com/shunmoridev/mame-tts)（shunmoridev、Apache-2.0）— 標準の声のモデル。極小版の声のお手本と学習プログラムの一部
- [Kokoro-82M](https://huggingface.co/hexgrad/Kokoro-82M)（hexgrad、Apache-2.0）— mame-tts の声のモデルに含まれる英語の声のお手本（kome-tts では使っていません）

評価と学習には、次のデータを使いました。文そのものは含めていません。

- [JSUT](https://sites.google.com/site/shinnosuketakamichi/publication/jsut) — 読みとアクセントの評価
- [ITAコーパス](https://github.com/mmorise/ita-corpus) — 読みの評価
- [JKYB](https://github.com/sbintuitions/Joyo-Kanji-Yomi-Benchmark) — 漢字の読みの評価と、補正表作り（半分ずつ）
- [日本語版ウィキペディア](https://ja.wikipedia.org/) — 補正表作りと、アクセントと極小版の声の学習
- [chibi-tts の例文集](https://github.com/simulacra-inc/chibi-tts/tree/main/src/chibi_tts/corpus)（CC0）— アクセントと極小版の声の学習

各プロジェクトの開発者に感謝します。

詳しいクレジットと変更点は [NOTICE](NOTICE) に書いてあります。
