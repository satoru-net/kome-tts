import sys,os,json
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import front as FR; from chibi_yomi import evaluate as E
os.chdir(FR.HERE+"/.."); 
for n in ("jsut","ita","cv","jkyb"):
    rows=[json.loads(l) for l in open(f"data/eval/{n}.jsonl")]; t=[E.TEXT[n](r) for r in rows]; O={}
    for name,f in (("規則だけ",False),("規則＋訂正表",True)): O[name]=[FR.feat.BAD.sub("","".join(k for _,k in ws)) or None for _,ws in FR.words(t,f)]
    print("\n".join(l for l in E.TABLES[n](rows,O) if l.startswith(("|","#"))),flush=True)
