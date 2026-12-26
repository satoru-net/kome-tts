"""The family tree as a picture: lineage.svg (README) and the same drawing in the page."""
import html
from page_face import FACE_PARTS, FACE_STYLE
def draw():
    o = []
    def box(x, y, w, h, name, sub="", kind="", size=16):
        o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" class="b {kind}"/>')
        c = x + w / 2; ls = sub.split("|") if sub else []; top = y + (h - (size + 3 + 15 * len(ls))) / 2 + size - 1
        o.append(f'<text x="{c}" y="{top}" class="n {kind}" font-size="{size}">{html.escape(name)}</text>')
        for i, l in enumerate(ls): o.append(f'<text x="{c}" y="{top + 17 + 15 * i}" class="s {kind}">{html.escape(l)}</text>')
    def arrow(x, y, x2, y2, label="", side=10, anchor="start", head=True):
        o.append(f'<path d="M{x} {y}L{x2} {y2 - 7}" class="a"/>' + (f'<path d="M{x2 - 5} {y2 - 8}h10l-5 8z" class="h"/>' if head else ""))
        if label:
            for i, l in enumerate(label.split("|")): o.append(f'<text x="{(x + x2) / 2 + side}" y="{(y + y2) / 2 + 1 + 14 * i - 7 * label.count("|")}" class="l" style="text-anchor:{anchor}">{l}</text>')
    o.append('<text x="122" y="26" class="k">声</text><text x="349" y="26" class="k">読みとアクセント</text>')
    box(14, 40, 104, 58, "Irodori-TTS", "大規模モデル", size=15); box(130, 40, 104, 58, "tiny-voca", "英語TTS", size=15); box(266, 40, 166, 58, "Haqumei", "辞書による解析", size=15)
    arrow(66, 98, 98, 146, "合成音声|で学習", -12, "end"); arrow(182, 98, 150, 146, "波形生成|の方式", 12); arrow(349, 98, 349, 146, "正解データ")
    box(14, 146, 220, 58, "chibi-tts", "453万パラメータ"); box(266, 146, 166, 58, "chibi-yomi", "1,028万パラメータ")
    arrow(124, 204, 124, 252, "知識蒸留")
    box(14, 252, 220, 58, "mame-tts", "音響モデル 38万パラメータ")
    arrow(124, 310, 124, 358, "モデルを使用", head=False); arrow(349, 204, 349, 358, "アクセントの|知識蒸留", -10, "end", False)
    o.append('<rect x="6" y="358" width="434" height="262" rx="16" class="f"/>')
    o.append(f'<g transform="translate(378 322) scale(.62)">{FACE_PARTS}</g><text x="223" y="383" class="t">kome-tts</text>')
    o.append('<path d="M124 350V389" class="a"/><path d="M119 388h10l-5 8z" class="h"/><path d="M349 350V389" class="a"/><path d="M344 388h10l-5 8z" class="h"/>')
    box(22, 396, 204, 58, "標準版", "音響モデル 176.2 KB", "w"); box(258, 396, 166, 58, "アクセント推定モデル", "113.9 KB・独自", "w", 14)
    arrow(124, 454, 124, 508, "知識蒸留")
    box(22, 508, 204, 96, "極小版〜100KB版", "音響モデル|15.8 / 30.4 / 58.9 / 99.1 KB", "y"); box(258, 508, 166, 96, "漢字の読み", "OS標準の辞書機能|＋補正辞書 10.8 KB", "w")
    return "".join(o)
STYLE = '''.b{fill:#fff;stroke:#b9c9c0;stroke-width:1.5}.b.w{stroke:none}.b.y{fill:#f2c14e;stroke:none}.f{fill:#1d4a35}
text{font-family:-apple-system,"Hiragino Sans","Noto Sans JP",sans-serif;text-anchor:middle;fill:#1c2420}.n{font-weight:700}.s{font-size:12px;fill:#54625a}.s.y{fill:#3c3110}.k{font-size:14px;font-weight:700;fill:#1b6b48}.l{font-size:12px;fill:#54625a}.t{font-size:19px;font-weight:700;fill:#fff}
.a{fill:none;stroke:#5c8a73;stroke-width:2}.h{fill:#5c8a73}.f~.a{stroke:#a9cdb9}.f~.h{fill:#a9cdb9}.f~.l{fill:#d6e7dd}''' + FACE_STYLE + '.mouth{display:none}'
ALT = "系譜図：Irodori-TTS の合成音声と tiny-voca の波形生成方式から chibi-tts、その知識蒸留で mame-tts、そのモデルを使う kome-tts 標準版、さらに知識蒸留した極小版から100KB版。アクセントは Haqumei、chibi-yomi、kome-tts のアクセント推定モデルの順。漢字の読みはOS標準の辞書機能。"
def svg(): return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 446 630" role="img" aria-label="{ALT}"><style>{STYLE}</style><rect width="446" height="630" rx="14" fill="#f4f8f5"/>{draw()}</svg>'
if __name__ == "__main__":
    import sys; open(sys.argv[1], "w").write(svg())
