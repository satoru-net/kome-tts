"""data/fix/*.jsonl (chain/pairs.py) -> a new table of corrections for the iPhone's tokenizer, each one tried on other sentences.
usage: remake.py OUT.json [compressed bytes allowed]"""
import json, lzma, os, sys, time
from collections import Counter, defaultdict
R = os.path.expanduser("~/jmini-tts/")
LIMIT = int(sys.argv[2]) if len(sys.argv) > 2 else 30000


def rows(name, keep=lambda i: True):
    """(previous word, word, next word, system reading, right reading)"""
    for i, l in enumerate(open(os.environ.get("FIXDIR", R + "data/fix") + f"/{name}.jsonl")):
        if not keep(i):
            continue
        ws = json.loads(l)[1]
        for j, (w, k, g) in enumerate(ws):
            if g is None or not k or len(w) > 8:
                continue
            yield ws[j - 1][0] if j else "", w, ws[j + 1][0] if j + 1 < len(ws) else "", k, g or k


def keys(p, w, n):
    return f"{p}|{w}|", f"|{w}|{n}", f"|{w}|"


def look(table, p, w, n, k):
    """-> (the entry used, reading)"""
    for q in keys(p, w, n):
        if q in table:
            return q, table[q]
    return None, k


def gains(table, data):
    """What each entry in use adds over the table without it."""
    g = Counter()
    seen = Counter()
    for p, w, n, k, y in data:
        q, got = look(table, p, w, n, k)
        if q is None:
            continue
        ks = keys(p, w, n)
        rest = next((table[x] for x in ks[ks.index(q) + 1:] if x in table and x != q), k)
        seen[q] += 1
        g[q] += (got == y) - (rest == y)
    return g, seen


def pack(table):
    s = "".join(f"{k}\t{v}\n" for k, v in sorted(table.items())).encode()
    return len(lzma.compress(s, format=lzma.FORMAT_XZ, check=lzma.CHECK_NONE, preset=9 | lzma.PRESET_EXTREME))


if __name__ == "__main__":
    t0 = time.time()
    train = list(rows("train"))
    wrong = {w for _, w, _, k, y in train if k != y}
    train = [r for r in train if r[1] in wrong]
    valid = [r for r in rows("valid") if r[1] in wrong]
    human = [r for r in rows("jkyb", lambda i: i % 2 == 0) if r[1] in wrong]
    print(f"{len(wrong)} words differ somewhere; {len(train)} {len(valid)} {len(human)} places, {time.time() - t0:.0f}s", flush=True)
    table = {}
    one = defaultdict(Counter)
    system = defaultdict(Counter)
    for p, w, n, k, y in train:
        one[w][y] += 1
        system[w][k] += 1
    for w, c in one.items():
        y, m = c.most_common(1)[0]
        k, s = system[w].most_common(1)[0]
        if y != k and m >= 3 and m - c[k] >= 3 and m >= .5 * sum(c.values()):
            table[f"|{w}|"] = y
    for side in (0, 1):
        near = defaultdict(Counter)
        for p, w, n, k, y in train:
            q = p if side == 0 else n
            if q and len(q) <= 6:
                near[(q, w, k)][y] += 1
        more = {}
        for (q, w, k), c in near.items():
            y, m = c.most_common(1)[0]
            base = table.get(f"|{w}|", k)
            if y != base and m >= 3 and m >= .75 * sum(c.values()):
                more[f"{q}|{w}|" if side == 0 else f"|{w}|{q}"] = y
        table.update(more)
    print("candidates", len(table), "bytes", pack(table), flush=True)
    for turn in range(6):
        a, sa = gains(table, train)
        b, sb = gains(table, valid)
        h, sh = gains(table, human)
        drop = [q for q in table if a[q] <= 0 or b[q] < 0 or h[q] < 0 or (sb[q] and b[q] == 0 and sb[q] >= 3) or (not sb[q] and a[q] < 5)]
        print("turn", turn, "dropped", len(drop), "of", len(table), flush=True)
        if not drop:
            break
        for q in drop:
            del table[q]
    a, _ = gains(table, train)
    b, _ = gains(table, valid)
    order = sorted(table, key=lambda q: -(a[q] + 3 * b[q]) / (len((q + table[q]).encode()) + 2))
    low, high = 0, len(order)
    while low < high:
        mid = (low + high + 1) // 2
        if pack({q: table[q] for q in order[:mid]}) <= LIMIT:
            low = mid
        else:
            high = mid - 1
    table = {q: table[q] for q in order[:low]}
    table.update({"|こんにちは|": "コンニチワ", "|こんばんは|": "コンバンワ", "|今日は|": "キョウワ"})
    json.dump(table, open(sys.argv[1], "w"), ensure_ascii=False, indent=0)
    print("kept", len(table), "bytes", pack(table), f"{time.time() - t0:.0f}s")
