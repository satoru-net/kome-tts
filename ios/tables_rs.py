"""The tables of the Python way, written as Rust (ios/engine/src/tables.rs), as ios/tables.py does for Swift."""
import json, os, sys
root = os.path.expanduser("~/chibi_mini")
sys.path.insert(0, root + "/chain")
import front as FR, numbers_ja as N, kanji_ja as KJ
from chibi_yomi.text import MORAS
q = lambda s: json.dumps(s, ensure_ascii=False)
arr = lambda v: "&[" + ", ".join(map(q, v)) + "]"
pairs = lambda d: "&[" + ", ".join(f"({q(k)}, {q(v)})" for k, v in d.items()) + "]"
nums = lambda d: "&[" + ", ".join(f"({k}, {q(v)})" for k, v in d.items()) + "]"
out = ["// Written by tables_rs.py", "type S = &'static str;"]
out.append(f"pub const MORAS: &[S] = {arr(MORAS)};")
out.append(f"pub const LETTERS: &[S] = {arr(FR.NAMES[c] for c in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ')};")
out.append(f"pub const NEW: &[S] = {arr(sorted(FR.NEW))};")
out.append(f"pub const K: &[(S, S)] = {pairs(N.K)};")
out.append(f"pub const SS: &[(S, S)] = {pairs(N.S)};")
out.append("pub const H: &[(S, [S; 3])] = &[" + ", ".join(f"({q(k)}, [{', '.join(map(q, v))}])" for k, v in N.Hh.items()) + "];")
out.append("pub const P: &[(S, S, &[(i64, S)])] = &[" + ", ".join(f"({q(k)}, {q(a)}, {nums(b)})" for k, (a, b) in N.P.items()) + "];")
out.append(f"pub const DAY: &[(i64, S)] = {nums(N.DAY)};")
out.append(f"pub const TSU: &[S] = {arr([''] + N.TSU[1:])};")
out.append(f"pub const NOT: &[(S, S)] = {pairs(KJ.NOT)};")
out.append(f"pub const BEFORE: S = {q(KJ.BEFORE)};")
open(root + "/ios/engine/src/tables.rs", "w").write("\n".join(out) + "\n")
