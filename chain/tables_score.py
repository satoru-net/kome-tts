"""Tables of corrections side by side with the iPhone's tokenizer: usage tables_score.py NAME=fix.json ...
JSUT, ITA and the half of JKYB that remake.py never saw have readings by people; the 6,000 Wikipedia sentences have the released model's."""
import json, os, sys
R = os.path.expanduser("~/jmini-tts/")
os.environ.setdefault("OSTOK", R + "ios/sim/run.sh")
sys.path.insert(0, R + "chain")
import front as FR
from chibi_yomi import evaluate as E
from wide import same

T = {"なし": {}}
for a in sys.argv[1:]:
    n, p = a.split("=")
    T[n] = json.load(open(p))
kana = lambda ws, t: "".join(FR.feat.BAD.sub("", k) for _, k in FR.join(FR.fix(ws, t))) or None
for name in ("jsut", "ita", "jkyb"):
    rows = [json.loads(l) for l in open(R + f"data/eval/{name}.jsonl")]
    if name == "jkyb":
        used = {json.loads(l)[0] for i, l in enumerate(open(os.environ.get("FIXDIR", R + "data/fix") + "/jkyb.jsonl")) if i % 2 == 0}
        rows = [r for r in rows if r["text"] not in used]
    ws = [w for _, w in FR.words([E.TEXT[name](r) for r in rows], False)]
    print(name, "\n".join(l for l in E.TABLES[name](rows, {n: [kana(w, t) for w in ws] for n, t in T.items()}) if l.startswith("|")), flush=True)
wiki = [json.loads(l) for l in open(R + "data/fix/test.jsonl")]
ws = [w for _, w in FR.words([w[0] for w in wiki], False)]
ok = {n: [same(kana(w, t) or "", r[2]) for w, r in zip(ws, wiki)] for n, t in T.items()}
for n, v in ok.items():
    print("wiki", n, sum(v), "/", len(v), f"{sum(v) / len(v):.1%}")
