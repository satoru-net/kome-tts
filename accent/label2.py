"""OS readings of the training sentences and the teacher's accent answer for each mora -> accent/data2.npz"""
import sys,os,gzip,json,random,time
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from feat import *
sys.path.insert(0,HERE+'/../chain'); import front as FR
from multiprocessing import get_context
def work(t):
    return [(p,features(FR.row(ws))[0]) for p,ws in FR.words(t)]
if __name__=="__main__":
    import torch
    N=int(sys.argv[1]); rng=random.Random(0); os.chdir(HERE+"/.."); t0=time.time()
    wiki=[]
    for p in ("03","09","13"): wiki+=gzip.open(f"data/wiki-{p}.txt.gz","rt").read().split("\n")[:-1]
    rng.shuffle(wiki); wiki=wiki[:N]
    talk=[json.loads(l) for l in open(os.path.expanduser("~/pokka_ios/src-chibi-tts/src/chibi_tts/corpus/texts.jsonl"))]
    vt=[r["text"] for r in talk if r["split"]!="train"]; tt=[r["text"] for r in talk if r["split"]=="train"]
    texts=[norm(t) for t in vt+tt+wiki]; nv,nt=len(vt),len(tt)
    with get_context("spawn").Pool(10) as pool:
        F=[f for part in pool.imap(work,[texts[i:i+5000] for i in range(0,len(texts),5000)]) for f in part]
    texts=[a for a,_ in F]; F=[b for _,b in F]
    print(f"features {len(F)} in {time.time()-t0:.0f}s",flush=True)
    dev="mps"; cfg,T=model_mini.teacher(dev); ci={c:i for i,c in enumerate(cfg["chars"])}
    ok=[i for i,f in enumerate(F) if 3<=len(f)<=250 and len(texts[i])<=200]
    off=np.zeros(len(F)+1,np.int64); off[1:]=np.cumsum([len(f) for f in F]); L=np.zeros((off[-1],7),np.float16)
    ok.sort(key=lambda i:len(F[i])); W=lambda n:-(-n//16)*16; b=[];bs=[]
    for i in ok:
        if b and W(len(F[i]))*(len(b)+1)>40000: bs.append(b); b=[]
        b.append(i)
    bs.append(b); done=0; t1=time.time()
    for n,b in enumerate(bs):
        tw=W(max(len(texts[i]) for i in b)); mw=W(max(len(F[i]) for i in b)); x=np.zeros((len(b),tw),np.int64); m=np.zeros((len(b),mw),np.int64)
        for r,i in enumerate(b): x[r,:len(texts[i])]=[ci.get(c,1) for c in texts[i]]; m[r,:len(F[i])]=F[i][:,0]
        x=torch.from_numpy(x).to(dev); m=torch.from_numpy(m).to(dev)
        with torch.no_grad(),torch.autocast(dev,dtype=torch.bfloat16):
            a=torch.cat([v.float() for v in T.accent(m,m>0,T.encode(x,x>0),x>0)],-1).half().cpu().numpy()
        for r,i in enumerate(b): L[off[i]:off[i+1]]=a[r,:len(F[i])]
        done+=len(b)
        if n%200==0: print(done,f"{done/(time.time()-t1):.0f}/s",flush=True)
    use=np.zeros(len(F),bool); use[ok]=True
    np.savez(HERE+"/data2.npz",f=np.concatenate(F),l=L,off=off,use=use,nv=nv,nt=nt)
    print("saved",len(ok),f"{time.time()-t0:.0f}s")
