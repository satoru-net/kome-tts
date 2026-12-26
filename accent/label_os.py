"""The teacher's accents on the words as the iPhone and Windows cut them -> accent/data-os.npz (sentences of data/fix, data/fix-win)"""
import sys,os,json,time
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from feat import *
sys.path.insert(0,HERE+'/../chain'); import front as FR, torch
os.chdir(HERE+"/.."); t0=time.time(); texts=[];F=[];nv=0
for part in ("valid","train"):
    for d,table in (("fix","fix.json"),("fix-win","fix-win.json")):
        T=json.load(open("chain/"+table))
        for i,line in enumerate(open(f"data/{d}/{part}.jsonl")):
            if part=="valid" and i>=1000: break
            t,ws,_=json.loads(line); f=features(FR.row(FR.join(FR.fix([(w[0],w[1]) for w in ws],T))))[0]
            if 3<=len(f)<=250 and len(t)<=200: texts.append(t); F.append(f)
        if part=="valid": print(d,"valid to",len(F))
    if part=="valid": nv=len(F)
print("features",len(F),f"{time.time()-t0:.0f}s",flush=True)
dev="mps"; cfg,T=model_mini.teacher(dev); ci={c:i for i,c in enumerate(cfg["chars"])}
off=np.zeros(len(F)+1,np.int64); off[1:]=np.cumsum([len(f) for f in F]); L=np.zeros((off[-1],7),np.float16)
W=lambda n:-(-n//16)*16; bs=[];b=[]
for i in sorted(range(len(F)),key=lambda i:len(F[i])):
    if b and W(len(F[i]))*(len(b)+1)>40000: bs.append(b); b=[]
    b.append(i)
bs.append(b)
for b in bs:
    x=np.zeros((len(b),W(max(len(texts[i]) for i in b))),np.int64); m=np.zeros((len(b),W(max(len(F[i]) for i in b))),np.int64)
    for r,i in enumerate(b): x[r,:len(texts[i])]=[ci.get(c,1) for c in norm(texts[i])[:len(texts[i])]]; m[r,:len(F[i])]=F[i][:,0]
    x=torch.from_numpy(x).to(dev); m=torch.from_numpy(m).to(dev)
    with torch.no_grad(),torch.autocast(dev,dtype=torch.bfloat16): a=torch.cat([v.float() for v in T.accent(m,m>0,T.encode(x,x>0),x>0)],-1).half().cpu().numpy()
    for r,i in enumerate(b): L[off[i]:off[i+1]]=a[r,:len(F[i])]
np.savez(HERE+"/data-os.npz",f=np.concatenate(F),l=L,off=off,nv=nv); print("saved",len(F),f"{time.time()-t0:.0f}s")
