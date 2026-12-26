"""JSUT accents with the words as each system cuts them. usage: score4.py words | score4.py NAME ... (accent/NAME.bin)"""
import sys,os,json
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
R=os.path.expanduser("~/jmini-tts/"); rows=[json.loads(l) for l in open(R+"data/eval/jsut.jsonl")]
if sys.argv[1]=="words":
    sys.path.insert(0,R+"chain"); import front as FR
    json.dump(FR.words([r["text"] for r in rows],False),open(f"{R}data/jsut-words-{sys.argv[2]}.json","w"),ensure_ascii=False); sys.exit()
sys.path.insert(0,R+"chain"); import front as FR, net4, net
from feat import *; from decode import decode; from ending import polite; from chibi_yomi import evaluate as EV; from chibi_yomi.text import assemble,BOUNDARIES
import torch
def run(n,f):
    with torch.no_grad(): p=n(torch.from_numpy(f.astype(np.int64))[None])[0]
    return decode(p)
for o,t in (("iphone","fix.json"),("win","fix-win.json")):
    p=f"{R}data/jsut-words-{o}.json"
    if not os.path.exists(p): continue
    T=json.load(open(R+"chain/"+t)); W=[features(FR.row(FR.join(FR.fix([tuple(w) for w in ws],T)))) for _,ws in json.load(open(p))]; O={}
    for name in sys.argv[1:]:
        n=net.load(HERE+"/accent.bin") if name=="now" else net4.unpack(f"{HERE}/{name}.bin"); O[name]=[polite(assemble(m,*run(n,f),BOUNDARIES)) for f,m in W]
    print(o,*[l for l in EV.jsut_table(rows,O) if l.startswith("|") and "---" not in l],sep="\n",flush=True)
