"""usage: train4.py NAME MINUTES D LOOPS H FF  (accent/data2.npz + data-os.npz -> accent/NAME.bin)"""
import sys,os,time,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from net4 import *
here=os.path.dirname(os.path.abspath(__file__)); name=sys.argv[1]; minutes=float(sys.argv[2]); sizes=[int(x) for x in sys.argv[3:7]]; dev="mps"; torch.manual_seed(0); rng=np.random.default_rng(0)
z=np.load(here+"/data2.npz"); f,l,off,use,nv,nt=(z[k] for k in("f","l","off","use","nv","nt")); 
o=np.load(here+"/data-os.npz"); n0=len(off)-1; f=np.concatenate([f,o["f"]]).astype(np.int32); l=np.concatenate([l,o["l"]]); off=np.concatenate([off,off[-1]+o["off"][1:]]); nos=int(o["nv"]); use=np.concatenate([use,np.ones(len(o["off"])-1,bool)]); ln=np.diff(off)
idx=np.arange(len(ln)); vt=idx[:nv][use[:nv]]; rest=idx[nv+nt:n0][use[nv+nt:n0]]; vw=rest[:1500]; vi=idx[n0:n0+nos//2]; vm=idx[n0+nos//2:n0+nos]; wiki=np.concatenate([rest[1500:],idx[n0+nos:],idx[n0+nos:]]); talk=idx[nv:nv+nt][use[nv:nv+nt]]
def batch(b):
    w=-(-int(ln[b].max())//16)*16; x=np.zeros((len(b),w,6),np.int32); y=np.zeros((len(b),w,7),np.float32)
    for r,i in enumerate(b): x[r,:ln[i]]=f[off[i]:off[i+1]]; y[r,:ln[i]]=l[off[i]:off[i+1]]
    return torch.from_numpy(x).to(dev),torch.from_numpy(y).to(dev)
def cut(order,size=24000):
    out=[];b=[]
    for i in order:
        if b and -(-ln[i]//16)*16*(len(b)+1)>size: out.append(np.array(b)); b=[]
        b.append(i)
    return out+[np.array(b)]
def stream():
    while True:
        e=np.concatenate([wiki]+[talk]*max(1,round(len(wiki)*.15/len(talk)))); e=e[np.argsort(ln[e]+rng.random(len(e))*8)]; bs=cut(e);
        for k in rng.permutation(len(bs)): yield bs[k]
D,R,H,FF=sizes; net=Loop(D,H,FF,R).to(dev); n=sum(p.numel() for p in net.parameters()); print(f"{n:,} parameters, wiki {len(wiki)} talk {len(talk)}",flush=True)
G=((0,2),(2,5),(5,7))
def ev(ids):
    net.eval(); ok=t=mo=mt=0
    with torch.no_grad():
        for b in cut(ids[np.argsort(ln[ids])]):
            x,y=batch(b); p=net(x); m=x[...,1]>0; s=torch.stack([p[...,a:c].argmax(-1)==y[...,a:c].argmax(-1) for a,c in G[:2]]).all(0)|~m; ok+=int(s.all(1).sum()); t+=len(b); mo+=int((s&m).sum()); mt+=int(m.sum())
    net.train(); return f"sentence {ok/t:.3f} mora {mo/mt:.4f}"
def mk(): return torch.optim.AdamW(net.parameters(),2e-3,weight_decay=.01,betas=(.9,.98))
opt=mk(); t0=time.time(); st=stream(); step=seen=0; q=False; nxt=60; tot=torch.zeros((),device=dev); k=0
while (fr:=(time.time()-t0)/(minutes*60))<1:
    if not q and fr>.6: quantize_aware(net); q=True; print("4-bit from here",flush=True)
    lr=2.5e-3*min(1,(step+1)/400)*(.02+.98*.5*(1+math.cos(math.pi*fr)))
    for g in opt.param_groups: g["lr"]=lr
    b=next(st); x,y=batch(b); m=(x[...,1]>0).float()
    with torch.autocast(dev,dtype=torch.bfloat16): p=net(x)
    p=p.float(); loss=sum(((u:=y[...,a:c].log_softmax(-1)).exp()*(u-p[...,a:c].log_softmax(-1))).sum(-1) for a,c in G); loss=(loss*m).sum()/m.sum()
    opt.zero_grad(set_to_none=True); loss.backward(); torch.nn.utils.clip_grad_norm_(net.parameters(),1.); opt.step(); step+=1; seen+=len(b); tot+=loss.detach(); k+=1
    if time.time()-t0>nxt:
        nxt+=180; v=(tot/k).item(); tot.zero_(); k=0; print(f"{(time.time()-t0)/60:4.1f} min step {step} seen {seen} loss {v:.4f} | mac {ev(vw)} | iphone {ev(vi)} | win {ev(vm)} | talk {ev(vt)}",flush=True)
        if not math.isfinite(v): sys.exit("not finite")
out=f"{here}/{name}.bin"; pack(net,out,sizes); net=unpack(out).to(dev); print(f"file {os.path.getsize(out):,} bytes; read back: mac {ev(vw)} | iphone {ev(vi)} | win {ev(vm)} | talk {ev(vt)}")
