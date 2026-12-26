"""The tables of the Python way, written as Swift; and test/want.txt, its answers for the evaluation sentences."""
import json, os, sys
root = os.path.expanduser("~/chibi_mini")
sys.path.insert(0, root + "/chain")
import speak
import front as FR, numbers_ja as N
from chibi_yomi.text import MORAS
q = lambda s: json.dumps(s, ensure_ascii=False)
arr = lambda v: "[" + ", ".join(map(q, v)) + "]"
dic = lambda d: "[" + ", ".join(f"{q(k)}: {q(v)}" for k, v in d.items()) + "]"
num = lambda d: "[" + (", ".join(f"{k}: {q(v)}" for k, v in d.items()) or ":") + "]"
out = ["// Written by ios/tables.py", "enum Tables {"]
out.append(f"    static let moras = {arr(MORAS)}")
out.append(f"    static let letters = {arr(FR.NAMES[c] for c in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ')}")
out.append(f"    static let new: Set<String> = {arr(sorted(FR.NEW))}")
out.append(f"    static let k: [String: String] = {dic(N.K)}")
out.append(f"    static let s: [String: String] = {dic(N.S)}")
out.append("    static let h: [String: [String]] = [" + ", ".join(f"{q(k)}: {arr(v)}" for k, v in N.Hh.items()) + "]")
out.append("    static let p: [String: (String, [Int: String])] = [" + ", ".join(f"{q(k)}: ({q(a)}, {num(b)})" for k, (a, b) in N.P.items()) + "]")
out.append(f"    static let day: [Int: String] = {num(N.DAY)}")
out.append(f"    static let tsu = {arr([''] + N.TSU[1:])}")
import kanji_ja as KJ
out.append(f"    static let not: [String: String] = {dic(KJ.NOT)}")
out.append(f"    static let before = {q(KJ.BEFORE)}")
out.append("}")
open(root + "/ios/App/Tables.swift", "w").write("\n".join(out) + "\n")
T = speak.Tiny()
rows = []
for name in ("jsut", "ita"):
    rows += [json.loads(l)["text"] for l in open(f"{root}/data/eval/{name}.jsonl")]
import re
src = open(os.path.expanduser("~/pokka_ios/compare.py")).read()
rows += re.search(r'T = """(.*?)"""', src, re.S).group(1).split("\n")
os.makedirs(root + "/ios/test", exist_ok=True)
with open(root + "/ios/test/want.txt", "w") as f:
    for t in rows:
        t = t.replace("\n", " ").replace("\t", " ")
        kana = "".join(k for _, k in FR.words([t])[0][1])
        f.write(t + "\t" + kana + "\t" + T.read(t)[1] + "\n")
print(len(rows), "sentences")
