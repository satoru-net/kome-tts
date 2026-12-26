"""Many sentences that no correction was made from (wiki-09): how often the small readings differ from the released model."""
import gzip, json, os, random, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import front as FR
import mine
from collections import Counter
from multiprocessing import get_context

N = int(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1].isdigit() else 6000


def same(a, b):
    from chibi_yomi.evaluate import normalized
    from chibi_yomi.text import moras_of
    try:
        return normalized(moras_of(a)) == normalized(moras_of(b))
    except ValueError:
        return False


def job(a):
    texts, truth = a
    out = []
    for fixed in (False, True):
        rows = FR.words(texts, fixed)
        out.append([same("".join(FR.feat.BAD.sub("", r) for _, r in ws), k) for (_, ws), k in zip(rows, truth)])
    return out, mine_fixed(texts, truth)


def mine_fixed(texts, truth):
    """The words that still differ, with the table in use."""
    plain = FR.words
    FR.words = lambda t, f: plain(t, True)
    try:
        return [c for c in mine.job((texts, truth)) if c[3]]
    finally:
        FR.words = plain


if __name__ == "__main__":
    import chibi_yomi
    t0 = time.time()
    os.chdir(FR.HERE + "/..")
    wiki = [t for t in gzip.open("data/wiki-09.txt.gz", "rt").read().split("\n") if 8 <= len(t) <= 70]
    T = sorted(random.Random(77).sample(wiki, N), key=len)
    R = chibi_yomi.load("teacher", "mps")
    R.set_dictionary(FR.WORDS)
    K = [r[2] for r in R.read_tokens(T, batch=128)]
    print(f"teacher {time.time() - t0:.0f}s", flush=True)
    z = list(zip(T, K))
    random.Random(1).shuffle(z)
    parts = [([a for a, _ in z[i:i + 500]], [b for _, b in z[i:i + 500]]) for i in range(0, N, 500)]
    with get_context("spawn").Pool(6) as pool:
        got = pool.map(job, parts)
    for i, name in enumerate(("規則だけ", "規則＋補正表")):
        ok = sum(sum(g[0][i]) for g in got)
        print(f"{name}: 先生と読みが同じ文 {ok}/{N} = {ok / N:.1%}")
    bad = [c for g in got for c in g[1]]
    count = Counter((w, k) for _, w, _, k in bad)
    print("まだ違う語", len(bad), "か所、種類", len(count), "うち1回だけ", sum(v == 1 for v in count.values()))
    print("多い順:", " ".join(f"{w}→{k}({v})" for (w, k), v in count.most_common(60)))
    once = [x for x, v in count.items() if v == 1]
    print("1回だけの例:", " ".join(f"{w}→{k}" for w, k in random.Random(3).sample(once, min(60, len(once)))))
    print(f"{time.time() - t0:.0f}s")
