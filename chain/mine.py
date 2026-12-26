"""Where the system and the released reading model differ -> a small table of corrections, chain/fix.json"""
import sys,os,gzip,json,random,time,difflib
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import front as FR
from collections import Counter,defaultdict
from multiprocessing import get_context
from chibi_yomi.text import split_moras,moras_of
from chibi_yomi.evaluate import normalized
def job(a):
    texts,truth=a; C=[]
    for (t,ws),k in zip(FR.words(texts,False),truth):
        ms=[];own=[]
        for i,(w,r) in enumerate(ws):
            r=FR.feat.BAD.sub("",r); m=split_moras(r); ms+=m; own+=[i]*len(m)
        km=split_moras(k)
        try: x=normalized(moras_of("".join(ms))); y=normalized(moras_of(k))
        except ValueError: continue
        if len(x)!=len(ms) or len(y)!=len(km): continue
        op=difflib.SequenceMatcher(None,x,y,autojunk=False).get_opcodes(); start={}
        for j,i in enumerate(own): start.setdefault(i,[j,j+1])[1]=j+1
        def at(j,end):
            for tag,a,b,c,d in op:
                if a<=j<=b and (j<b or end) and (j>a or not end): return c+(j-a) if tag=="equal" else (d if end else c) if j==(b if end else a) else None
            return None
        for i,(a,b) in start.items():
            c,d=at(a,False),at(b,True)
            if c is None or d is None or d<=c: continue
            same=x[a:b]==y[c:d]; got="" if same else "".join(km[c:d]); w=ws[i][0]; p=ws[i-1][0] if i else ""; n=ws[i+1][0] if i+1<len(ws) else ""
            if len(w)<=6: C.append((p,w,n,got))
    return C
if __name__=="__main__":
    import model_mini, chibi_yomi
    os.chdir(FR.HERE+"/.."); t0=time.time(); rng=random.Random(5); R=chibi_yomi.load("teacher","mps"); R.set_dictionary(FR.WORDS)
    talk=[json.loads(l)["text"] for l in open(os.path.expanduser("~/pokka_ios/src-chibi-tts/src/chibi_tts/corpus/texts.jsonl"))]
    wiki=[t for t in gzip.open("data/wiki-03.txt.gz","rt").read().split("\n") if 8<=len(t)<=70]; T=sorted(talk+rng.sample(wiki,int(sys.argv[1])),key=len)
    K=[r[2] for r in R.read_tokens(T,batch=256)]; print("teacher",f"{time.time()-t0:.0f}s",flush=True); z=list(zip(T,K)); rng.shuffle(z)
    with get_context("spawn").Pool(10) as pool: rows=[c for part in pool.imap(job,[([a for a,_ in z[i:i+2000]],[b for _,b in z[i:i+2000]]) for i in range(0,len(z),2000)]) for c in part]
    bad={w for _,w,_,g in rows if g}; rows=[r for r in rows if r[1] in bad]; table={}
    # single words first, then a neighbour where the word alone does not decide
    uni=defaultdict(Counter); [uni[w].update([g]) for _,w,_,g in rows]
    for w,c in uni.items():
        g,n=c.most_common(1)[0]
        if g and n>=4 and n>=.6*sum(c.values()): table[f"|{w}|"]=g
    for side in (0,1):
        ctx=defaultdict(Counter)
        for p,w,n,g in rows:
            q=p if side==0 else n
            if q and len(q)<=6: ctx[(q,w)].update([g])
        for (q,w),c in ctx.items():
            g,n=c.most_common(1)[0]; base=table.get(f"|{w}|","")
            if g and g!=base and n>=4 and n>=.8*sum(c.values()): table[f"{q}|{w}|" if side==0 else f"|{w}|{q}"]=g
    table.update({'|こんにちは|':'コンニチワ','|こんばんは|':'コンバンワ','|今日は|':'キョウワ'})
    json.dump(table,open(FR.HERE+"/fix.json","w"),ensure_ascii=False,indent=0); import lzma
    s="".join(f"{k}\t{v}\n" for k,v in sorted(table.items())).encode(); print(len(table),"corrections",len(s),"bytes, compressed",len(lzma.compress(s)),f"{time.time()-t0:.0f}s")
    print([x for x in table.items() if "曜" in x[0] or "種" in x[0] or "鳥" in x[0]][:12]); print(random.Random(1).sample(sorted(table.items()),25))
