"""The family tree as a picture: lineage.svg (README) and the same drawing in the page."""
import html
from page_face import FACE_PARTS, FACE_STYLE
def draw():
    o = []
    def box(x, y, w, h, name, sub="", kind="", size=16):
        o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" class="b {kind}"/>')
        c = x + w / 2; ls = sub.split("|") if sub else []; top = y + (h - (size + 3 + 16 * len(ls))) / 2 + size - 1
        o.append(f'<text x="{c}" y="{top}" class="n {kind}" font-size="{size}">{html.escape(name)}</text>')
        for i, l in enumerate(ls): o.append(f'<text x="{c}" y="{top + 18 + 16 * i}" class="{'z' if i == 0 else 's'} {kind}">{html.escape(l)}</text>')
    def arrow(x, y, x2, y2, label="", side=10, anchor="start", head=True):
        o.append(f'<path d="M{x} {y}L{x2} {y2 - 7}" class="a"/>' + (f'<path d="M{x2 - 5} {y2 - 8}h10l-5 8z" class="h"/>' if head else ""))
        if label:
            for i, l in enumerate(label.split("|")): o.append(f'<text x="{(x + x2) / 2 + side}" y="{(y + y2) / 2 + 1 + 14 * i - 7 * label.count("|")}" class="l" style="text-anchor:{anchor}">{l}</text>')
    o.append('<text x="122" y="26" class="k">声</text><text x="349" y="26" class="k">読みとアクセント</text>')
    box(14, 40, 104, 76, "Irodori-TTS", "約3.5 GB|大規模モデル", size=15); box(130, 40, 104, 76, "tiny-voca", "18 MB|英語TTS", size=15); box(266, 40, 166, 76, "Haqumei", "約33 MB|辞書による解析", size=15)
    arrow(66, 116, 98, 164, "合成音声|で学習", -12, "end"); arrow(182, 116, 150, 164, "波形生成|の方式", 12); arrow(349, 116, 349, 164, "正解データ")
    box(14, 164, 220, 76, "chibi-tts", "3.1 MB|453万パラメータ"); box(266, 164, 166, 76, "chibi-yomi", "6.8 MB|1,028万パラメータ")
    arrow(124, 240, 124, 288, "知識蒸留")
    box(14, 288, 220, 76, "mame-tts", "約634 KB|うち音響モデル 202 KB")
    arrow(124, 364, 124, 412, "モデルを使用", head=False); arrow(349, 240, 349, 412, "アクセントの|知識蒸留", -10, "end", False)
    o.append('<rect x="6" y="412" width="434" height="290" rx="16" class="f"/>')
    o.append(f'<g transform="translate(378 376) scale(.62)">{FACE_PARTS}</g><text x="223" y="437" class="t">kome-tts</text>')
    o.append('<path d="M124 404V443" class="a"/><path d="M119 442h10l-5 8z" class="h"/><path d="M349 404V443" class="a"/><path d="M344 442h10l-5 8z" class="h"/>')
    box(22, 450, 204, 76, "標準版", "300.9 KB|うち音響モデル 176.2 KB", "w"); box(258, 450, 166, 76, "アクセント推定モデル", "113.9 KB|約21万パラメータ", "w", 14)
    arrow(124, 526, 124, 580, "知識蒸留")
    box(22, 580, 204, 106, "kome.min-tts", "140.6 KB|うち音響モデル 15.8 KB|ほかに30・60・100KB版", "y"); box(258, 580, 166, 106, "漢字の読み", "10.8 KB|補正辞書のみ|（OS標準の辞書機能を利用）", "w")
    return "".join(o)
STYLE = '''.b{fill:#fff;stroke:#b9c9c0;stroke-width:1.5}.b.w{stroke:none}.b.y{fill:#f2c14e;stroke:none}.f{fill:#1d4a35}
text{font-family:-apple-system,"Hiragino Sans","Noto Sans JP",sans-serif;text-anchor:middle;fill:#1c2420}.n{font-weight:700}.s{font-size:11.5px;fill:#54625a}.z{font-size:14px;font-weight:700;fill:#1b6b48}.z.y{fill:#1c2420}.s.y{fill:#3c3110}.k{font-size:14px;font-weight:700;fill:#1b6b48}.l{font-size:12px;fill:#54625a}.t{font-size:19px;font-weight:700;fill:#fff}
.a{fill:none;stroke:#5c8a73;stroke-width:2}.h{fill:#5c8a73}.f~.a{stroke:#a9cdb9}.f~.h{fill:#a9cdb9}.f~.l{fill:#d6e7dd}''' + FACE_STYLE + '.mouth{display:none}'
ALT = "系譜図：Irodori-TTS の合成音声と tiny-voca の波形生成方式から chibi-tts、その知識蒸留で mame-tts、そのモデルを使う kome-tts 標準版、さらに知識蒸留した kome.min-tts と30KB版から100KB版。アクセントは Haqumei、chibi-yomi、kome-tts のアクセント推定モデルの順。漢字の読みはOS標準の辞書機能。サイズは Irodori-TTS 約3.5 GB、tiny-voca 18 MB、chibi-tts 3.1 MB、mame-tts 約634 KB、kome-tts 標準版 300.9 KB、kome.min-tts 140.6 KB。"
def svg(): return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 446 712" role="img" aria-label="{ALT}"><style>{STYLE}</style><rect width="446" height="712" rx="14" fill="#f4f8f5"/>{draw()}</svg>'
if __name__ == "__main__":
    import sys; open(sys.argv[1], "w").write(svg())
