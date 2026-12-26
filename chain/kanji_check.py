"""Kanji numerals: readings before and after chain/kanji_ja.py, on JSUT and ITA (readings by people) and on unseen Wikipedia (against the released model)."""
import gzip, json, os, random, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import front as FR
from wide import same
from chibi_yomi import evaluate as E

def run(texts, on):
    FR.KANJI = on
    return ["".join(FR.feat.BAD.sub("", k) for _, k in ws) for _, ws in FR.words(texts)]

if __name__ == "__main__":
    import chibi_yomi
    os.chdir(FR.HERE + "/..")
    for n in ("jsut", "ita"):
        rows = [json.loads(l) for l in open(f"data/eval/{n}.jsonl")]
        t = [E.TEXT[n](r) for r in rows]
        print("\n".join(l for l in E.TABLES[n](rows, {k: [x or None for x in run(t, on)] for k, on in (("前", False), ("後", True))}) if l.startswith("|")))
    pat = re.compile("[一二三四五六七八九十百千]")
    wiki = [t for t in gzip.open("data/wiki-09.txt.gz", "rt").read().split("\n") if 8 <= len(t) <= 70 and pat.search(t)]
    T = sorted(random.Random(int(sys.argv[1]) if len(sys.argv)>1 else 78).sample(wiki, 4000), key=len)
    R = chibi_yomi.load("teacher", "mps")
    R.set_dictionary(FR.WORDS)
    K = [r[2] for r in R.read_tokens(T, batch=128)]
    a, b = run(T, False), run(T, True)
    ch = [(t, x, y, k, same(x, k), same(y, k)) for t, x, y, k in zip(T, a, b, K) if not same(x, y)]
    print("wiki 4000: 先生と同じ", sum(map(same, a, K)), "→", sum(map(same, b, K)), "変わった", len(ch), "良くなった", sum(c[5] and not c[4] for c in ch), "悪くなった", sum(c[4] and not c[5] for c in ch))
    json.dump(ch, open("/private/tmp/claude-501/s/083646150554/scratchpad/changed.json", "w"), ensure_ascii=False)
    for name, f in (("悪くなった", lambda c: c[4] and not c[5]), ("どちらも違う", lambda c: not c[4] and not c[5])):
        print("##", name)
        for c in [c for c in ch if f(c)][:22]:
            i = next(i for i, (p, q) in enumerate(zip(c[1] + " ", c[2] + " ")) if p != q)
            print(c[0][:70], "|", c[1][max(0, i - 4):i + 8], "→", c[2][max(0, i - 4):i + 8])
