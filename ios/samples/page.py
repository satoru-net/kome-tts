"""text.txt -> ~/kome-tts/site/index.html; every sound of the page is made in the browser (web/try.js)"""
import hashlib, os
from lineage import ALT, svg
from page_face import FACE, FACE_STYLE
H = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.expanduser("~/kome-tts/site")
os.makedirs(OUT, exist_ok=True)
L = open(H + "/text.txt").read().strip().split("\n")
# file name, folder of micro/, name, voice bytes, parameters
V = [("16kb", "q15-e", "kome-min.tts", 15808, "約3万"), ("30kb", "q30-e", "kome-30k.tts", 30368, "約6.5万"),
     ("standard", "q60-e2", "kome.tts", 58948, "約13.6万")]
REST = 113904 + 10812     # accents and corrections
SHORT = ["あいさつ", "天気", "お手伝い", "数字と助数詞", "電車と料金", "昔話", "橋・端・箸"]
chips = "".join(f'<button type="button" data-example="{i}" data-text="{t}">{n}</button>\n' for i, (t, n) in enumerate(zip(L, SHORT), 1))
rows = "".join(f'<button type="button" data-voice="{v}" data-name="{n}（{b / 1000:.1f} KB）" aria-pressed="{str(v == "16kb").lower()}"><span class="pot"><i style="--r:{(b / 58948) ** .5:.3f}">{FACE}</i></span><span class="kb">{b / 1000:.1f}<small>KB</small></span><span class="name">{n}</span></button>\n' for v, d, n, b, q in V)
sizes = "".join(f'<tr><th scope="row">{n}</th><td>{b / 1000:.1f} KB</td><td>{(b + REST) / 1000:.1f} KB</td><td>{q}</td></tr>\n' for v, d, n, b, q in V)
# the server keeps scripts for hours: a new version gets a new address
W = H + "/../../web/"
js, mini = open(W + "try.js").read(), open(W + "mini.js").read()
wasm = open(W + "target/wasm32-unknown-unknown/release/kome_web.wasm", "rb").read()
voices = b"".join(open(f"{OUT}/voice-{v}.lzma", "rb").read() for v, *_ in V if v != "standard")     # the standard one is inside the wasm
faces = open(W + "faces.js").read()
ver = hashlib.sha256((js + faces + mini + svg()).encode() + wasm + voices).hexdigest()[:8]
assert js.count("./mini.js") == 1 and js.count("fetch(f)") == 1
open(OUT + "/faces.js", "w").write(faces)
open(OUT + "/try.js", "w").write(js.replace("./mini.js", f"./mini.js?v={ver}").replace("./faces.js", f"./faces.js?v={ver}").replace("fetch(f)", f'fetch(f + "?v={ver}")'))
open(OUT + "/mini.js", "w").write(mini)
open(OUT + "/lamejs.js", "w").write(open(W + "lamejs/lamejs.js").read())
open(OUT + "/lineage.svg", "w").write(svg())
open(OUT + "/kome.wasm", "wb").write(wasm)
open(OUT + "/index.html", "w").write(f"""<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>kome-tts：音響モデル15.8KBの日本語音声合成</title>
<meta name="description" content="音響モデル15.8KBの kome-min.tts から kome.tts まで、3つのサイズをブラウザで試せる、日本語専用の軽量音声合成（試作版）。音声サンプルとソースコード。">
<meta property="og:type" content="website"><meta property="og:site_name" content="kome-tts"><meta property="og:locale" content="ja_JP">
<meta property="og:url" content="https://git.satoru.net/kome-tts/">
<meta property="og:title" content="kome-tts：音響モデル15.8KBの日本語音声合成">
<meta property="og:description" content="日本語専用の軽量音声合成。3つのサイズの声を、ブラウザで試せます。">
<meta property="og:image" content="https://git.satoru.net/kome-tts/card.png?v={__import__('hashlib').md5(open(OUT + '/card.png', 'rb').read()).hexdigest()[:8]}">
<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:image:alt" content="kome-tts。声のデータ、わずか15.8KB">
<meta name="twitter:card" content="summary_large_image">
<style>
:root{{color-scheme:light dark;--bg:#fff;--ink:#1c2420;--dim:#5b6760;--line:#d9e0dc;--link:#1b6b48}}
@media (prefers-color-scheme:dark){{:root{{--bg:#131816;--ink:#e6ece8;--dim:#9daaa3;--line:#2f3a35;--link:#7fd0a6}}}}
*{{box-sizing:border-box}}
body{{margin:0;background:var(--bg);color:var(--ink);font:17px/1.8 "Hiragino Sans","Noto Sans JP",system-ui,sans-serif}}
main{{max-width:680px;margin:0 auto;padding:24px 20px 64px}}
h1{{font-size:clamp(29px,7.6vw,56px);line-height:1.2;margin:0 0 16px;text-wrap:balance}}
.nw{{white-space:nowrap}}
h2{{font-size:21px;margin:48px 0 8px}}
h3{{font-size:17px;margin:28px 0 8px}}
p{{margin:0 0 12px}}
a{{color:var(--link)}}
ol{{list-style:none;margin:0;padding:0}}
li{{padding:18px 0;border-top:1px solid var(--line)}}
li p{{margin-bottom:10px}}
audio{{display:block;width:100%;height:44px}}
.cmp{{margin-bottom:12px;font-size:15px}}
.cmp th[scope=col]{{text-align:right;padding-right:0;color:var(--dim)}}
.cmp td{{padding-left:10px}}
.line th[scope=row]{{font-size:14px;color:var(--dim);line-height:1.5}}
.line th b{{font-size:16px;color:var(--ink)}}
.line .us td{{font-weight:700}}
.line .us th,.line .us td{{background:color-mix(in srgb,var(--link) 12%,transparent)}}
.tree{{display:block;width:100%;max-width:520px;height:auto;margin:20px auto 28px}}
.cmp small{{color:var(--dim);font-size:13px}}
.sum th,.sum td{{font-weight:600}}
dl{{margin:0}}
dt{{font-weight:600;padding-top:14px;border-top:1px solid var(--line)}}
dd{{margin:2px 0 14px}}
table{{border-collapse:collapse;width:100%}}
th,td{{text-align:left;padding:8px 12px 8px 0;border-top:1px solid var(--line);font-weight:400}}
td{{text-align:right;padding-right:0;white-space:nowrap;font-variant-numeric:tabular-nums}}
header{{background:#1d4a35;color:#fff}}
.in{{max-width:860px;margin:0 auto;padding:40px 20px 28px}}
.lead{{max-width:36em;color:#dbe8e0}}
.tool{{margin-top:28px}}
.tool label,.tool h2{{display:block;margin:0 0 6px;font-size:15px;font-weight:400;color:#c3d7cb}}
.type{{position:relative;background:#fff;border-radius:8px}}
#back{{position:absolute;inset:0 auto 0 0;width:100%;max-width:100%;overflow:hidden;color:transparent;border-radius:8px;white-space:pre-wrap;overflow-wrap:break-word;pointer-events:none;user-select:none;-webkit-user-select:none}}
#back mark{{color:transparent;background:#ffd970;border-radius:4px;box-shadow:0 0 0 2px #ffd970}}
#back,textarea{{margin:0;padding:14px 16px;font:inherit;font-size:clamp(19px,3.4vw,25px);line-height:1.5;letter-spacing:normal}}
textarea{{position:relative;display:block;width:100%;color:#16241c;background:transparent;border:0;border-radius:8px;resize:vertical;field-sizing:content;min-height:3.9em}}
button,select{{font:inherit;cursor:pointer}}
.chips{{display:flex;gap:8px;margin:12px -20px 24px;padding:0 20px;overflow-x:auto;scrollbar-width:none}}
.chips button{{flex:none;padding:6px 14px;font-size:15px;color:#fff;background:transparent;border:1px solid #7fa28f;border-radius:6px}}
.chips button[aria-pressed=true]{{background:#fff;color:#1d4a35;border-color:#fff}}
.tool h2#up{{margin-top:16px}}
#refs{{display:grid;grid-template-columns:1fr 1fr;gap:8px}}
#refs button{{display:flex;flex-wrap:wrap;align-items:baseline;gap:2px 12px;padding:12px 14px;border:2px solid transparent;border-radius:8px;background:#285a43;color:#fff;font:inherit;text-align:left;cursor:pointer}}
#refs b{{font-size:17px}}#refs span{{font-size:13px;color:#c3d7cb}}
#refs button[aria-pressed=true]{{background:#fff;color:#1d4a35;border-color:#f2c14e}}#refs button[aria-pressed=true] span{{color:#3c5a4a}}
#voices{{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px}}
#voices button{{display:flex;flex-direction:column;align-items:center;padding:12px 2px 10px;color:#fff;background:#275b43;border:2px solid transparent;border-radius:8px}}
.pot{{height:84px;display:flex;align-items:center}}
.pot i{{display:block;height:calc(82px*var(--r));transform-origin:50% 100%;transform:translateY(calc(var(--m,0)*-4px)) scale(calc(1 - var(--m,0)*.03),calc(1 + var(--m,0)*.05))}}
.pot svg,#kome svg{{display:block;height:100%;width:auto;overflow:visible}}
{FACE_STYLE}
.eyes{{transform-origin:42px 64px;animation:blink 5s infinite}}
#voices button:nth-child(2) .eyes{{animation-delay:-1.1s}}#voices button:nth-child(3) .eyes{{animation-delay:-2.3s}}#voices button:nth-child(4) .eyes{{animation-delay:-3.2s}}#voices button:nth-child(5) .eyes{{animation-delay:-4.1s}}
@keyframes blink{{0%,95%,100%{{transform:scaleY(1)}}97.5%{{transform:scaleY(.1)}}}}
.top{{display:flex;justify-content:space-between;align-items:center;gap:16px}}
#kome{{--m:0;flex:none;height:clamp(104px,20vw,172px);transform:translateY(calc(var(--m)*-6px))}}
#kome svg{{filter:drop-shadow(0 0 calc(3px + var(--m)*16px) rgb(111 242 184/.5))}}
.mouth{{transform-origin:42px 75px;transform:scale(calc(.8 + var(--m,0)*.5),calc(.3 + var(--m,0)*1.2));opacity:min(1,calc(var(--m,0)*12))}}
.smile{{opacity:calc(1 - var(--m,0)*12)}}
@media (prefers-reduced-motion:reduce){{.eyes{{animation:none}}#kome,.pot i{{transform:none}}}}
.kb{{font-size:clamp(15px,4vw,24px);font-weight:600;line-height:1.3;font-variant-numeric:tabular-nums;white-space:nowrap}}
.kb small{{font-size:.6em;font-weight:400;margin-left:.15em}}
@media (max-width:480px){{.kb small{{display:block;font-size:12px;margin:-3px 0 0;text-align:center}}}}
.name{{font-size:13px;color:#c3d7cb;white-space:nowrap}}
#voices button[aria-pressed=true]{{background:#fff;color:#1d4a35;border-color:#f2c14e}}
#voices button[aria-pressed=true] .body{{fill:#f2c14e}}#voices button[aria-pressed=true] .limb{{fill:#e0a92f}}#voices button[aria-pressed=true] .shine{{stroke:#fbe3a6}}
#voices button[aria-pressed=true] .name{{color:#3c5a4a}}
#wave{{display:block;width:100%;height:72px;margin:18px 0 14px;cursor:pointer;touch-action:pan-y}}
.bar{{display:flex;flex-wrap:wrap;gap:10px;align-items:center}}
.bar button,.bar select{{min-height:46px;padding:0 16px;color:#fff;background:transparent;border:1px solid #7fa28f;border-radius:8px}}
.bar select{{padding:0 8px;background:#1d4a35}}
.bar #go{{min-width:128px;font-weight:600;font-size:18px;color:#1d4a35;background:#f2c14e;border-color:#f2c14e}}
#tune{{margin:14px 0 0;padding:14px 16px;border-radius:8px;background:#285a43}}
#tune[hidden]{{display:none}}
.dial{{display:grid;grid-template-columns:7.4em 3em minmax(0,1fr) 3.2em 3.4em;gap:8px;align-items:center;min-height:40px}}
#fx{{margin-top:8px;border-top:1px solid #4f7a65}}#fx summary{{min-height:44px;padding:10px 0;color:#fff;cursor:pointer}}.foot.flat{{margin:0}}.foot.end{{padding-top:10px;border-top:1px solid #4f7a65}}
.dial label,.foot label{{margin:0!important;color:#fff!important}}
.dial span{{font-size:13px;color:#c3d7cb}}.dial span:first-of-type,.dial output{{text-align:right}}
.dial output{{font-size:15px;font-variant-numeric:tabular-nums}}
.dial input{{width:100%;height:32px;margin:0;accent-color:#f2c14e}}
.dial input:disabled{{opacity:.35}}
.foot{{display:flex;flex-wrap:wrap;gap:10px;align-items:center;margin-top:10px}}
.foot label{{display:flex!important;align-items:center;gap:8px;min-height:40px;margin-right:auto!important}}
.foot input[type=checkbox]{{width:20px;height:20px;margin:0;accent-color:#f2c14e}}
#tune button{{min-height:40px;padding:0 14px;font-size:15px;color:#fff;background:transparent;border:1px solid #7fa28f;border-radius:8px}}
#tune button:disabled{{opacity:.45;cursor:default}}
#keep-name{{flex:1 1 9em;min-width:0;min-height:40px;padding:0 12px;font:inherit;font-size:16px;color:#16241c;background:#fff;border:0;border-radius:8px}}
@media (max-width:480px){{.dial{{grid-template-columns:7.2em minmax(0,1fr) 3.2em;gap:6px}}.dial label{{font-size:14px!important}}.dial span{{display:none}}.bar #go{{flex:1 1 0;min-width:0}}.bar #all{{flex:0 0 auto}}.bar #adjust,.bar .split{{flex:1 1 40%}}.bar #save{{padding:0 6px}}}}
.tool .bar{{gap:8px}}.bar button{{padding:0 10px;white-space:nowrap}}.bar #go{{min-width:98px}}
.bar #loop{{flex:none!important;width:46px;padding:0;display:grid;place-items:center}}.bar #loop[aria-pressed=true]{{color:#1d4a35;background:#f2c14e;border-color:#f2c14e}}
.bar #preset{{width:112px;padding:0 4px 0 8px;border-radius:8px 0 0 8px}}
.bar #faces{{flex:none;width:46px;height:46px;padding:2px;margin-left:-9px;border-radius:0 8px 8px 0;background:#285a43}}
#faces svg{{display:block;width:100%;height:100%;overflow:visible}}
.bar #faces[aria-expanded=true]{{background:#dcefe4;border-color:#f2c14e}}
#gallery{{margin-top:14px}}#gallery[hidden]{{display:none}}
#gallery h3{{margin:12px 0 6px;font-size:14px;font-weight:400;color:#c3d7cb}}#gallery h3:first-child{{margin-top:0}}
.tiles{{display:grid;grid-template-columns:repeat(auto-fill,minmax(92px,1fr));gap:8px}}
.tiles button{{--m:0;display:flex;flex-direction:column;align-items:center;gap:6px;min-width:0;padding:10px 2px 8px;font:inherit;color:#fff;background:#275b43;border:2px solid transparent;border-radius:8px;cursor:pointer}}
.tiles svg{{height:78px;overflow:visible;transform-origin:50% 100%;transform:translateY(calc(var(--m)*-4px)) scale(calc(1 - var(--m)*.03),calc(1 + var(--m)*.05))}}
.tiles span{{font-size:13px;line-height:1.35;white-space:pre-line;text-align:center}}
.tiles button[aria-pressed=true]{{color:#1d4a35;border-color:#f2c14e}}
.tiles button[aria-pressed=true]{{background:#dcefe4}}
@media (hover:hover){{.tiles button:not([aria-pressed=true]):hover{{border-color:#7fa28f}}}}
@media (max-width:480px){{.tiles{{grid-template-columns:repeat(4,minmax(0,1fr));gap:6px}}.tiles svg{{height:66px}}.tiles span{{font-size:12px;letter-spacing:-.03em}}.bar .speed{{flex:1 1 0}}.bar .speed #preset{{flex:1;width:auto}}}}
.split{{display:flex}}
.split #save{{flex:1;border-radius:8px 0 0 8px}}
.bar .split select{{flex:none;width:44px;padding:0 0 0 44px;border-left:0;border-radius:0 8px 8px 0;-webkit-appearance:none;appearance:none;cursor:pointer;background:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 12 8'%3E%3Cpath fill='%23fff' d='M0 0h12L6 8z'/%3E%3C/svg%3E") center/12px 8px no-repeat}}
.split option{{color:#16241c;background:#fff}}
.bar .split:hover>*{{border-color:#fff}}
.tool .speed{{margin:0;display:flex;align-items:center;gap:8px}}
#state{{min-height:1.8em;margin:12px 0 0;font-size:15px;color:#dbe8e0}}
header :focus-visible{{outline:3px solid #f2c14e;outline-offset:2px}}
@media (hover:hover){{.chips button:hover,.bar button:not(#go):hover{{border-color:#fff}}#voices button:not([aria-pressed=true]):hover{{border-color:#7fa28f}}}}
@media (max-width:480px){{.in{{padding-top:28px}}.fit{{font-size:13px}}.fit th,.fit td{{padding-left:3px;padding-right:3px;white-space:nowrap}}#voices{{gap:4px;grid-template-columns:repeat(3,minmax(0,1fr))}}.name{{font-size:11px;letter-spacing:-.03em}}.pot{{height:72px}}.pot i{{height:calc(72px*var(--r))}}.bar #go,.bar #all{{flex:1 1 40%}}}}
nav{{display:flex;flex-wrap:wrap;gap:4px 18px;margin-top:16px}}
pre{{overflow-x:auto;padding:12px;border:1px solid var(--line);border-radius:6px;font-size:14px;line-height:1.6}}
ul,.steps{{list-style:disc;margin:0 0 12px;padding-left:1.4em}}
.steps{{list-style:decimal}}
ul li,.steps li{{padding:3px 0;border:0}}
.wide{{overflow-x:auto}}
.dim{{color:var(--dim);font-size:15px}}
</style>
</head>
<body>
<header id="try"><div class="in">
<div class="top"><h1>音響モデル、<span class="nw">わずか 15.8 KB。</span></h1><div id="kome">{FACE}</div></div>
<p class="lead">kome-tts（米）は、米粒サイズを目指した日本語専用の軽量音声合成（TTS）エンジンです。入力したテキストを、このブラウザの中でその場で音声にします。</p>
<div class="tool">
<label for="text">読み上げるテキスト</label>
<div class="type"><div id="back" aria-hidden="true"></div><textarea id="text" maxlength="300" rows="2" spellcheck="false">{L[6]}</textarea></div>
<div class="chips" role="group" aria-label="例文">{chips}</div>
<h2 id="sz">モデルのサイズ</h2>
<div id="voices" role="group" aria-labelledby="sz">
{rows}</div>
<h2 id="up">教師モデルなどと比較</h2>
<div id="refs" role="group" aria-labelledby="up">
<button type="button" data-voice="chibi" data-name="chibi-tts" aria-pressed="false"><b>chibi-tts</b><span>教師モデル 3.1 MB</span></button>
<button type="button" data-voice="mame" data-name="mame-tts" aria-pressed="false"><b>mame-tts</b><span>音響モデル 202 KB</span></button>
</div>
<canvas id="wave" height="72" role="slider" tabindex="0" aria-label="再生位置" aria-valuemin="0" aria-valuemax="100" aria-valuenow="0"></canvas>
<div class="bar"><button id="go" type="button">再生</button><button id="all" type="button">すべて順に再生</button><button id="loop" type="button" aria-pressed="false" aria-label="ループ再生" title="ループ再生"><svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M17 2l4 4-4 4M3 11V9a3 3 0 0 1 3-3h15M7 22l-4-4 4-4M21 13v2a3 3 0 0 1-3 3H3"/></svg></button>
<label class="speed">プリセット <select id="preset"></select></label><button id="faces" type="button" aria-expanded="false" aria-controls="gallery" aria-label="アイコンの一覧から選ぶ" title="アイコンの一覧から選ぶ"></button>
<button id="adjust" type="button" aria-expanded="false" aria-controls="tune">声を調整</button>
<span class="split"><button id="save" type="button">WAVで保存</button><select id="kind" aria-label="保存する形式" title="保存する形式"><option value="wav">WAV</option><option value="mp3">MP3</option></select></span></div>
<div id="gallery" hidden></div>
<div id="tune" role="group" aria-label="声の調整" hidden>
<div class="dial"><label for="t-speed">話速</label><span>遅い</span><input type="range" id="t-speed" data-set="speed" min="50" max="250" step="1"><span>速い</span><output id="t-speed-v" for="t-speed"></output></div>
<div class="dial"><label for="t-pitch">高さ</label><span>低い</span><input type="range" id="t-pitch" data-set="pitch" min="15" max="200" step="1"><span>高い</span><output id="t-pitch-v" for="t-pitch"></output></div>
<div class="dial"><label for="t-accent">アクセント</label><span>弱い</span><input type="range" id="t-accent" data-set="accent" min="0" max="200" step="1"><span>強い</span><output id="t-accent-v" for="t-accent"></output></div>
<div class="dial"><label for="t-timbre">声質</label><span>太い</span><input type="range" id="t-timbre" data-set="timbre" min="65" max="135" step="1"><span>幼い</span><output id="t-timbre-v" for="t-timbre"></output></div>
<div class="dial"><label for="t-volume">音量</label><span>小さい</span><input type="range" id="t-volume" data-set="volume" min="0" max="300" step="1"><span>大きい</span><output id="t-volume-v" for="t-volume"></output></div>
<div class="dial"><label for="t-gap">文の間</label><span>短い</span><input type="range" id="t-gap" data-set="gap" min="0" max="3" step="0.1"><span>長い</span><output id="t-gap-v" for="t-gap"></output></div>
<div class="foot flat"><label><input type="checkbox" id="flat"> 棒読み</label></div>
<details id="fx"><summary>効果（ささやき、響き、電話の音など）</summary>
<div class="dial"><label for="t-whisper">ささやき</label><span>なし</span><input type="range" id="t-whisper" data-set="whisper" min="0" max="100" step="1"><span>強い</span><output id="t-whisper-v" for="t-whisper"></output></div>
<div class="dial"><label for="t-low">低い声を重ねる</label><span>なし</span><input type="range" id="t-low" data-set="low" min="0" max="100" step="1"><span>強い</span><output id="t-low-v" for="t-low"></output></div>
<div class="dial"><label for="t-crowd">大勢の声</label><span>なし</span><input type="range" id="t-crowd" data-set="crowd" min="0" max="100" step="1"><span>強い</span><output id="t-crowd-v" for="t-crowd"></output></div>
<div class="dial"><label for="t-shake">震え</label><span>なし</span><input type="range" id="t-shake" data-set="shake" min="0" max="100" step="1"><span>強い</span><output id="t-shake-v" for="t-shake"></output></div>
<div class="dial"><label for="t-wobble">ふらつき</label><span>なし</span><input type="range" id="t-wobble" data-set="wobble" min="0" max="100" step="1"><span>強い</span><output id="t-wobble-v" for="t-wobble"></output></div>
<div class="dial"><label for="t-mask">機械加工</label><span>なし</span><input type="range" id="t-mask" data-set="mask" min="0" max="100" step="1"><span>強い</span><output id="t-mask-v" for="t-mask"></output></div>
<div class="dial"><label for="t-rough">ひずみ</label><span>なし</span><input type="range" id="t-rough" data-set="rough" min="0" max="100" step="1"><span>強い</span><output id="t-rough-v" for="t-rough"></output></div>
<div class="dial"><label for="t-muffle">こもり</label><span>なし</span><input type="range" id="t-muffle" data-set="muffle" min="0" max="100" step="1"><span>強い</span><output id="t-muffle-v" for="t-muffle"></output></div>
<div class="dial"><label for="t-phone">電話の音</label><span>なし</span><input type="range" id="t-phone" data-set="phone" min="0" max="100" step="1"><span>強い</span><output id="t-phone-v" for="t-phone"></output></div>
<div class="dial"><label for="t-noise">雑音</label><span>なし</span><input type="range" id="t-noise" data-set="noise" min="0" max="100" step="1"><span>強い</span><output id="t-noise-v" for="t-noise"></output></div>
<div class="dial"><label for="t-breath">仮面の呼吸音</label><span>なし</span><input type="range" id="t-breath" data-set="breath" min="0" max="100" step="1"><span>強い</span><output id="t-breath-v" for="t-breath"></output></div>
<div class="dial"><label for="t-echo">こだま</label><span>なし</span><input type="range" id="t-echo" data-set="echo" min="0" max="100" step="1"><span>強い</span><output id="t-echo-v" for="t-echo"></output></div>
<div class="dial"><label for="t-reverb">響き</label><span>なし</span><input type="range" id="t-reverb" data-set="reverb" min="0" max="100" step="1"><span>強い</span><output id="t-reverb-v" for="t-reverb"></output></div>
</details>
<div class="foot end"><button id="plain" type="button">標準に戻す</button></div>
<form id="keep" class="foot"><input id="keep-name" maxlength="20" placeholder="設定の名前" aria-label="設定の名前" autocomplete="off"><button>この設定を保存</button><button id="remove" type="button" hidden>選んだ設定を削除</button></form>
</div>
<p id="state" role="status">初回のみ、約7.8MBをダウンロードします。</p>
</div>
</div></header>
<main>
<p class="dim">音声はすべて、ボタンを押したときにブラウザ内で合成しています。テキストは外部に送信しません。プリセットの横の絵を押すと、アイコンの一覧が開きます。アイコンは、押すとその声で再生し、もう一度押すと止まります。再生中に別のサイズを選んだり、声を調整したりすると、同じ位置から切り替わります。読み上げ中の語には、背景色が付きます。効果の「ささやき」は、kome-tts の音声だけに効きます。保存した設定は、このブラウザの中だけに残ります。米粒の面積は、音響モデルのサイズに比例しています。mame-tts と chibi-tts は、各プロジェクトが公開しているエンジンとモデルを、選択したときに追加で読み込みます（約0.7 MBと約3.8 MB）。音声は、すべて共通の mio です。聞き比べやすいよう、mame-tts は音量のみ1.6倍に上げています。Irodori-TTS は約3.5 GBあるため、このページでは動作しません。ブラウザからはOSの読み取得機能を利用できないため、このデモでは読みとアクセントの推定に chibi-yomi（6.8MB）を使用しています（形容詞「いい」のアクセントのみ補正）。</p>

<h2>概要</h2>
<p>漢字の読みにはOS標準の辞書機能を利用し、オフラインで動作します。kome.tts は音質を優先したモデル、<b>kome-min.tts</b> はサイズの限界を検証した最小版です。kome-min.tts は音質がやや劣化しますが、試聴した範囲では、発話内容は問題なく聞き取れます。</p>
<p>サンプリング周波数 24kHz ／ 女性音声1種（mio） ／ Apache License 2.0</p>
<p class="dim">chibi-tts をベースにした非公式の派生プロジェクトです。音響モデルの構造には mame-tts のものを使用しています。各作者による公式・公認のものではありません。現在は試作版です。</p>
<nav aria-label="目次"><a href="app/">Macアプリ</a><a href="source/">ソースコード</a><a href="#size">サイズ</a><a href="#compare">比較</a><a href="#standalone">辞書内蔵版</a><a href="#how">アーキテクチャ</a><a href="#score">ベンチマーク</a><a href="#use">使い方</a><a href="#origin">学習データ</a><a href="#thanks">謝辞</a></nav>

<h2 id="app">アプリとウェブ版「軽量TTS-Navi」</h2>
<p><a href="app/"><img src="app/card.png?v=2e0c2058" width="1200" height="630" alt="軽量TTS-Navi。いろんな軽量TTSで音声合成を試せる" style="display:block;width:100%;height:auto;border-radius:10px"></a></p>
<p>kome-ttsとほかの軽量TTSを、同じ文で聞き比べられます。<a href="app/">Macアプリ</a>（無料、5.0 MB、macOS 14 以降、Apple シリコン）と、<a href="https://tts-navi.satoru.net/">ウェブ版</a>があります。</p>

<h2 id="size">モデルのサイズ</h2>
<div class="wide"><table class="cmp">
<tr><td></td><th scope="col">音響モデル</th><th scope="col">データ合計</th><th scope="col">パラメータ数</th></tr>
{sizes}</table></div>
<p>音響モデルは3サイズとも、chibi-tts を直接の教師とする知識蒸留で学習しました。日本語の1音声に絞ることで、kome.tts でも58.9 KBに収めています。chibi-tts と同じ80文を合成して比べると、帯域ごとの音量の差は、kome.tts で平均約0.3 dB、kome-30k.tts で約0.2 dB、kome-min.tts で約0.4 dBです。声の高さや響きの再現度は、サイズが大きいほど高くなります。</p>
<p>いずれも、エンコーダとデコーダを各1ブロックに減らして反復使用し、重みの大部分を3ビットに量子化しています。モデルと学習コードは、リポジトリの voice/micro にあります。</p>

<h3>kome.tts の内訳</h3>
<table>
<tr><th scope="row">漢字の読み（OS標準の辞書機能）</th><td>0 KB</td></tr>
<tr><th scope="row">補正辞書</th><td>11 KB</td></tr>
<tr><th scope="row">アクセント推定モデル</th><td>114 KB</td></tr>
<tr><th scope="row">音響モデル</th><td>59 KB</td></tr>
<tr class="sum"><th scope="row">合計</th><td>184 KB</td></tr>
</table>
<p class="dim">可逆圧縮（xz）後のサイズです。プログラム本体は含みません。データを含む実行ファイルは、Windows（ARM64）版で約1MBです。</p>

<h2 id="compare">コンセプト：軽量化の系譜</h2>
<p>kome-tts は、日本語TTSの軽量化を受け継いだプロジェクトです。</p>
<img class="tree" src="lineage.svg?v={ver}" width="446" height="672" alt="{ALT}">
<p class="dim">chibi-tts と chibi-yomi は4ビット版、Haqumei は辞書を含む配布パッケージ（macOS版）のサイズです。mame-tts は英語とランタイムを含みます。kome-tts はデータの合計です。</p>
<div class="wide"><table class="cmp line">
<tr><td></td><th scope="col">データサイズ</th><th scope="col">パラメータ数</th><th scope="col">読みの<br>文正解率</th><th scope="col">アクセント<br>一致率</th></tr>
<tr><th scope="row"><b>Irodori-TTS</b><br>v4.1-Small</th><td>約3.5 GB</td><td>約7.7億</td><td>–</td><td>–</td></tr>
<tr><th scope="row"><b>chibi-tts</b><br>chibi-yomi を含む</th><td>約9.9 MB</td><td>約1,480万</td><td>83.1%</td><td>85.3%</td></tr>
<tr><th scope="row"><b>mame-tts</b><br>日本語部分</th><td>387 KB</td><td>約101万</td><td>79.6%</td><td>80.8%</td></tr>
<tr><th scope="row"><b>kome.tts</b><br>音質優先</th><td>184 KB</td><td>約35万</td><td>81.7%</td><td>83.9%</td></tr>
<tr class="us"><th scope="row"><b>kome-min.tts</b><br>最小版</th><td>141 KB</td><td>約24万</td><td>81.7%</td><td>83.9%</td></tr>
</table></div>
<p class="dim">Irodori-TTS は32ビット浮動小数点の重みと音声コーデックの合計（パラメータ数はコーデックを除く）、chibi-tts は4ビット版、mame-tts と kome-tts は同じ条件で可逆圧縮した値です。mame-tts は、英語とランタイムを含めた公開時のサイズが約634 KBです。精度はJSUT 1,000文を同じ評価プログラムで測定し、kome-tts はiPhoneの辞書を使用しました。Irodori-TTS の精度は、公開されている指標が異なるため掲載していません。kome-tts のサイズには、OSに内蔵された辞書を含みません。</p>
<dl>
<dt>Irodori-TTS（彩り）</dt><dd>表現力の高い大規模モデル。テキストによる声質の指定や、音声クローニングに対応しています。</dd>
<dt>chibi-tts（ちび）</dt><dd>Irodori-TTS の合成音声で学習した軽量モデル。この中では読みとアクセントの精度が最も高く、ブラウザで動作します。</dd>
<dt>mame-tts（豆）</dt><dd>chibi-tts からの知識蒸留で、さらに軽量化したモデル。英語にも対応し、ブラウザとNode.jsで単体動作します。</dd>
<dt>kome-tts（米）</dt><dd>日本語に限定し、漢字の読みをOS標準の辞書に任せることで、サイズを最小限に抑えました。その代わり、読みの取得機能を備えたOSでのみ動作します。</dd>
</dl>
<p>漢字の読みの推定には多くの語彙情報が必要で、モデルを小さくするほど精度が下がります。そこで、読みはOSに内蔵された辞書を利用し、アクセントのみを独自の軽量モデルで推定する構成にしました。ブラウザでの利用には chibi-tts や mame-tts が適しています。</p>

<h2 id="how">アーキテクチャ</h2>
<ol class="steps">
<li><strong>読みの取得</strong>：OSのAPIで文を単語に分割し、読みを取得します（macOS・iOSは CFStringTokenizer、Windowsは JapanesePhoneticAnalyzer）。</li>
<li><strong>読みの補正</strong>：誤読しやすい単語を補正辞書で修正し、数字と助数詞をルールベースで処理します。</li>
<li><strong>アクセント推定</strong>：軽量モデルがアクセント核とアクセント句の境界を推定します（約21万パラメータ）。</li>
<li><strong>音響モデル</strong>：音素の継続長と、約10ミリ秒ごとの音響特徴量を予測します（kome.tts で約13.6万パラメータ）。</li>
<li><strong>ボコーダー</strong>：音響特徴量から、信号処理で24kHzの波形を生成します。方式は chibi-tts と同じです。</li>
</ol>

<h2>モデルの軽量化</h2>
<dl>
<dt>OS標準の辞書の利用</dt>
<dd>読みに関する独自データは、誤読しやすい単語の補正辞書と、数字の読み上げルールのみです。読みの取得機能がない環境向けには、<a href="#standalone">辞書内蔵版</a>も配布しています。</dd>
<dt>重み共有</dt>
<dd>アクセント推定モデルでは、1つのブロックを6回反復して使用します。音響モデルでは、エンコーダを4回、デコーダを8回反復します。</dd>
<dt>知識蒸留</dt>
<dd>アクセントは chibi-yomi、音響モデルは chibi-tts を教師モデルとして学習しました。</dd>
<dt>量子化</dt>
<dd>重みの大部分を、アクセント推定モデルは4ビット、音響モデルは3ビットで保持しています。量子化を考慮した学習により、劣化を抑えています。</dd>
<dt>可逆圧縮</dt>
<dd>量子化した重みと補正辞書をLZMA2（xz形式）で圧縮し、起動時に展開します。値は完全に復元されるため、音質は変わりません。kome.tts は218 KBから184 KB（約16%減）、kome-min.tts は171 KBから141 KB（約18%減）になりました。</dd>
</dl>

<h2 id="score">ベンチマーク</h2>
<p>人手で正解を付与したデータで、読みとアクセントの精度を評価しました。</p>
<div class="wide"><table class="cmp fit">
<tr><td></td><th scope="col">kome-tts<br>iPhone</th><th scope="col">kome-tts<br>Windows</th><th scope="col">chibi<br>-tts</th><th scope="col">mame<br>-tts</th></tr>
<tr><th scope="row">JSUT<br><small>読み（文）</small></th><td>81.7%</td><td>83.4%</td><td>83.1%</td><td>79.6%</td></tr>
<tr><th scope="row">JSUT<br><small>アクセント</small></th><td>83.9%</td><td>未測定</td><td>85.3%</td><td>80.8%</td></tr>
<tr><th scope="row">ITA<br><small>読み（文）</small></th><td>89.4%</td><td>92.9%</td><td>90.6%</td><td>88.9%</td></tr>
<tr><th scope="row">JKYB<br><small>漢字の読み</small></th><td>97.5%</td><td>97.4%</td><td>97.2%</td><td>96.9%</td></tr>
</table></div>
<p class="dim">JSUTは1,000文、ITAは424文。JKYBの値は、kome-tts が補正辞書の作成に使用していない半分、chibi-tts と mame-tts が全体での結果です。chibi-tts は、chibi-yomi を含む配布版（4ビット）で測定しました。音声の自然性は未評価です。</p>
<h3 id="latency">応答速度</h3>
<p>テキストを渡してから、1文すべての音声ができるまでの時間です。短い文なら約0.02秒で応答します。</p>
<div class="wide"><table class="cmp fit">
<tr><td></td><th scope="col">起動</th><th scope="col">短い文<br><small>音声 約2秒</small></th><th scope="col">長い文<br><small>音声 約9.5秒</small></th></tr>
<tr><th scope="row">kome-min.tts</th><td>9 ms</td><td>16 ms</td><td>71 ms</td></tr>
<tr><th scope="row">kome-30k.tts</th><td>9 ms</td><td>16 ms</td><td>75 ms</td></tr>
<tr><th scope="row">kome.tts</th><td>11 ms</td><td>19 ms</td><td>83 ms</td></tr>
<tr><th scope="row">chibi-tts<br><small>参考</small></th><td>35 ms</td><td>25 ms</td><td>175 ms</td></tr>
<tr><th scope="row">mame-tts<br><small>参考</small></th><td>26 ms</td><td>41 ms<br><small>初音 7 ms</small></td><td>179 ms<br><small>初音 9 ms</small></td></tr>
</table></div>
<p class="dim">M3 Max搭載のMacで、CPUのみを使用し、41回測定した中央値の目安です。読みとアクセントの処理（短い文で約3 ms）を含みます。起動はモデルの読み込みと展開の時間です。kome-tts はネイティブ版、chibi-tts（4ビット版、読みの処理を含む）と mame-tts はNode.js版のため、実行環境が異なります。初音は、音が出始めるまでの時間です。mame-tts はストリーミングに対応しており、文の途中から再生を始められます。kome-tts は1文ずつ合成します。</p>
<p>iPhone 15 Proでは、最初の1文が42 msでした（以前の kome.tts、音響モデル176.2 KBでの測定）。</p>

<h2 id="standalone">辞書内蔵版</h2>
<p>Linux、Android、WebアプリなどOSの読み取得機能を利用できない環境や、ほかの環境への移植に向けた版です。漢字の読みとアクセントのモデルを内蔵し、JavaScript と WebAssembly だけで動作します。</p>
<div class="wide"><table class="sum">
<tr><th scope="row">音響モデル（kome-min.tts）</th><td>15.8 KB</td></tr>
<tr><th scope="row">漢字の読みとアクセント（mame-yomi）</th><td>213.1 KB</td></tr>
<tr><th scope="row">合計</th><td><b>228.9 KB</b></td></tr>
</table></div>
<p><a href="kome-tts-standalone.zip">辞書内蔵版をダウンロード（ZIP）</a></p>
<p class="dim">プログラム本体（約0.48 MB）と、英単語の読み辞書（54.4 KB、省略可能）は合計に含みません。読みとアクセントの推定には、mame-tts の mame-yomi を使用しています。読みの文正解率は79.6%、アクセント一致率は80.8%です（JSUT 1,000文）。macOS の Node.js と Chrome で動作を確認しました。そのほかの環境は未確認です。</p>

<h2 id="use">使い方</h2>
<p>Macですぐに使うには、アプリの<a href="app/">軽量TTS-Navi</a>をどうぞ。コマンドとiPhone用アプリは、ソースコードからビルドしてください。macOSでは Rust と Xcode が必要です。</p>
<pre><code>git clone https://git.satoru.net/kome-tts/source/kome-tts.git ~/kome-tts
cd ~/kome-tts/ios/engine
cargo build --release --target aarch64-apple-darwin
cd .. &amp;&amp; mkdir -p out
swiftc -O -import-objc-header App/mini.h App/Mini.swift App/Tables.swift samples/main.swift \\
  engine/target/aarch64-apple-darwin/release/libchibi_mini.a -o say
echo '橋の端で、箸を拾った。' | ./say App/Data out
afplay out/01.wav</code></pre>
<p>iOS、Windows、ブラウザでのビルド方法は、<a href="source/">README</a> を参照してください。</p>

<h2>動作環境</h2>
<dl>
<dt>macOS</dt><dd>動作確認済み</dd>
<dt>iOS</dt><dd>動作確認済み（iPhone 15 Pro、iOS 27.2.1）</dd>
<dt>Windows 11（ARM64）</dt><dd>動作確認済み（仮想マシン）</dd>
<dt>Windows（x64）</dt><dd>未確認</dd>
</dl>

<h2>制限事項</h2>
<p>人名、地名、専門用語などは誤読することがあります。英単語はアルファベットを1文字ずつ読み上げます。音声は1種類のみです。</p>

<h2 id="origin">音声モデルの学習データ</h2>
<p>本モデルの音声は、特定の人物の録音ではなく、AIによる合成音声を学習データとしています。テキストで声質を指定した Irodori-TTS の合成音声が、chibi-tts を経て、kome-tts に受け継がれています（<a href="#compare">系譜図</a>）。</p>
<p>mame-tts の README によると、Irodori-TTS の学習に使用された音声データの内訳は公開されていません。商用利用の際は、この点も考慮のうえ、利用者ご自身で判断してください。</p>

<h2>利用上の注意</h2>
<ul>
<li>本人の同意なく、実在の人物の声を模倣したり、なりすましに利用したりしないでください。</li>
<li>ディープフェイクなど人を欺く目的や、偽情報の拡散を目的とした音声の生成には利用しないでください。</li>
<li>生成された音声が、意図せず実在の人物の声に類似する可能性があります。</li>
</ul>
<p class="dim">Irodori-TTS と mame-tts の利用方針に沿ったお願いであり、ライセンスに条件を追加するものではありません。</p>

<h2>ライセンス</h2>
<p><a href="source/">Apache License 2.0</a></p>

<h2 id="thanks">謝辞</h2>
<p>本プロジェクトは、以下のプロジェクトの成果を利用・参照しています。</p>
<dl>
<dt><a href="https://github.com/n4ze3m/tiny-voca">tiny-voca</a>（Muhammed Nazeem、Apache-2.0）</dt><dd>chibi-tts の出発点となった英語TTS</dd>
<dt><a href="https://huggingface.co/Aratako/Irodori-TTS-v4.1-Small">Irodori-TTS</a>（Aratako、MIT）</dt><dd>chibi-tts の学習データに使用された日本語の合成音声</dd>
<dt><a href="https://github.com/simulacra-inc/chibi-tts">chibi-tts</a>（simulacra-inc、Apache-2.0）</dt><dd>音響モデルの教師モデルとボコーダー</dd>
<dt><a href="https://github.com/simulacra-inc/chibi-yomi">chibi-yomi</a>（simulacra-inc、Apache-2.0）</dt><dd>アクセント推定モデルの教師モデル、補正辞書の参照データ、ブラウザ版のG2P</dd>
<dt><a href="https://github.com/simulacra-inc/chibi-runtime">chibi-runtime</a>（simulacra-inc、Apache-2.0）</dt><dd>テキスト処理と、ブラウザ版での chibi-yomi の推論</dd>
<dt><a href="https://github.com/o24s/haqumei">Haqumei</a>（o24s、Apache-2.0）</dt><dd>chibi-tts の学習データの読みとアクセント</dd>
<dt><a href="https://github.com/shunmoridev/mame-tts">mame-tts</a>（shunmoridev、Apache-2.0）</dt><dd>音響モデルの構造と学習コードの一部、辞書内蔵版の読み</dd>
<dt><a href="https://huggingface.co/hexgrad/Kokoro-82M">Kokoro-82M</a>（hexgrad、Apache-2.0）</dt><dd>mame-tts の音響モデルに含まれる英語音声の教師モデル（kome-tts では未使用）</dd>
<dt><a href="https://github.com/shijinyu/lamejs">lamejs</a>（<a href="https://lame.sourceforge.io/">LAME</a> のJavaScript版、LGPL-3.0）</dt><dd>このページのMP3保存（無改変。<a href="source/tree/web/lamejs/">ソースとライセンス</a>）</dd>
</dl>
<p>評価と学習には、以下のデータを使用しています。データ本体は含みません。</p>
<ul>
<li><a href="https://sites.google.com/site/shinnosuketakamichi/publication/jsut">JSUT</a>：読みとアクセントの評価</li>
<li><a href="https://github.com/mmorise/ita-corpus">ITAコーパス</a>：読みの評価</li>
<li><a href="https://github.com/sbintuitions/Joyo-Kanji-Yomi-Benchmark">JKYB</a>：漢字の読みの評価と、補正辞書の作成（半分ずつ使用）</li>
<li><a href="https://ja.wikipedia.org/">日本語版ウィキペディア</a>：補正辞書の作成、アクセント推定モデルと音響モデルの学習</li>
<li><a href="https://github.com/simulacra-inc/chibi-tts/tree/main/src/chibi_tts/corpus">chibi-tts の例文集</a>（CC0）：アクセント推定モデルと音響モデルの学習</li>
</ul>
<p>各プロジェクトの開発者に感謝します。詳細なクレジットと変更点は、リポジトリの NOTICE に記載しています。</p>
</main>
<script type="module" src="try.js?v={ver}"></script>
</body>
</html>
""")
