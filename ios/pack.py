"""The data of the app: voice, accents and corrections, each in the xz container (lossless)."""
import json, lzma, os
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
data = root + "/ios/App/Data/"
def pack(b):
    # the weights are packed four bits at a time: which settings of LZMA suit them is found by trying
    best = None
    for lc in range(5):
        for lp in range(5 - lc):
            for pb in (0, 2):
                f = [{"id": lzma.FILTER_LZMA2, "preset": 9 | lzma.PRESET_EXTREME, "lc": lc, "lp": lp, "pb": pb}]
                p = lzma.compress(b, format=lzma.FORMAT_XZ, check=lzma.CHECK_NONE, filters=f)
                if best is None or len(p) < len(best): best = p
    assert lzma.decompress(best) == b
    return best
table = lambda f: "".join(f"{k}\t{v}\n" for k, v in sorted(json.load(open(root + "/chain/" + f)).items())).encode()
raw = lambda f: open(root + f, "rb").read()
for name, b in (("voice.lzma", raw("/voice/chibi-tts-looped-cnn.bin")), ("accent.lzma", raw("/accent/accent.bin")), ("fix.lzma", table("fix.json")), ("fix-win.lzma", table("fix-win.json"))):
    p = pack(b)
    open(data + name, "wb").write(p)
    print(name, len(b), "->", len(p))
