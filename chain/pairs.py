"""Sentences read by the iPhone's tokenizer (simulator) and by the released model, word by word -> data/fix/NAME.jsonl
Each line: [text, [[surface, system reading, what the model reads there ("" where the same, null where unclear)], ...], the model's reading]"""
import gzip, json, os, random, sys, time
R = os.path.expanduser("~/jmini-tts/")
os.environ.setdefault("OSTOK", R + "ios/sim/run.sh")
sys.path.insert(0, R + "chain")
import difflib
from multiprocessing import get_context
import front as FR
from chibi_yomi.evaluate import normalized
from chibi_yomi.text import moras_of, split_moras


def align(ws, k):
    ms, own = [], []
    for i, (w, r) in enumerate(ws):
        m = split_moras(FR.feat.BAD.sub("", r))
        ms += m
        own += [i] * len(m)
    km = split_moras(FR.feat.BAD.sub("", k))
    try:
        x, y = normalized(moras_of("".join(ms))), normalized(moras_of("".join(km)))
    except ValueError:
        return None
    if len(x) != len(ms) or len(y) != len(km):
        return None
    op = difflib.SequenceMatcher(None, x, y, autojunk=False).get_opcodes()
    span = {}
    for j, i in enumerate(own):
        span.setdefault(i, [j, j + 1])[1] = j + 1

    def at(j, end):
        for tag, a, b, c, d in op:
            if a <= j <= b and (j < b or end) and (j > a or not end):
                return c + (j - a) if tag == "equal" else (d if end else c) if j == (b if end else a) else None
        return None
    got = [None if i in span else "" for i in range(len(ws))]
    for i, (a, b) in span.items():
        c, d = at(a, False), at(b, True)
        if c is not None and d is not None and d > c:
            got[i] = "" if x[a:b] == y[c:d] else "".join(km[c:d])
    return [[w, FR.feat.BAD.sub("", r), g] for (w, r), g in zip(ws, got)]


def job(a):
    texts, truth = a
    out = []
    for t, (_, ws), k in zip(texts, FR.words(texts, False), truth):
        z = align(ws, k)
        if z:
            out.append([t, z, k])
    return out


def truth(name):
    if name == "jkyb":
        rows = [json.loads(l) for l in open(R + "data/eval/jkyb.jsonl")]
        return [r["text"] for r in rows], [r["yomi"] for r in rows]
    import chibi_yomi
    part, n, seed = {"train": ("03", 120000, 21), "valid": ("09", 40000, 22), "test": ("09", 6000, 23)}[name]
    wiki = [t for t in gzip.open(R + f"data/wiki-{part}.txt.gz", "rt").read().split("\n") if 8 <= len(t) <= 70]
    if part == "09":
        random.Random(9).shuffle(wiki)
        wiki = wiki[:900000] if name == "valid" else wiki[900000:]
    T = random.Random(seed).sample(wiki, n)
    if name == "train":
        T += [json.loads(l)["text"] for l in open(os.path.expanduser("~/pokka_ios/src-chibi-tts/src/chibi_tts/corpus/texts.jsonl"))]
    T = sorted((t.replace("\n", " ") for t in T), key=len)
    M = chibi_yomi.load(R + "teacher", "mps")
    M.set_dictionary(FR.WORDS)
    return T, [r[2] for i in range(0, len(T), 4096) for r in M.read_tokens(T[i:i + 4096], batch=256)]


if __name__ == "__main__":
    for name in sys.argv[1:]:
        t0 = time.time()
        T, K = truth(name)
        print(name, len(T), f"teacher {time.time() - t0:.0f}s", flush=True)
        z = list(zip(T, K))
        random.Random(1).shuffle(z)
        parts = [([a for a, _ in z[i:i + 1000]], [b for _, b in z[i:i + 1000]]) for i in range(0, len(z), 1000)]
        with get_context("spawn").Pool(8) as pool, open(R + f"data/fix/{name}.jsonl", "w") as f:
            for i, rows in enumerate(pool.imap(job, parts)):
                f.writelines(json.dumps(r, ensure_ascii=False) + "\n" for r in rows)
                if i % 20 == 0:
                    print(" ", i, "/", len(parts), f"{time.time() - t0:.0f}s", flush=True)
        print(name, "done", f"{time.time() - t0:.0f}s", flush=True)
