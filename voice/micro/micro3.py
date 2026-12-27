"""Several sizes of the voice at once, all taught by the same sentences of chibi-tts itself (the teacher takes most of the time).
usage: micro3.py STEPS NAME:D,EX,EB,EL,DB,DL,BITS...   -> NAME.bin, and NAME-now.bin every 10 minutes"""
import sys,copy; import micro as M; from micro import *; from micro2 import chibi,teach2
steps=int(sys.argv[1]); C=chibi(); M.teach=lambda T,r: teach2(C,r); torch.manual_seed(0); random.seed(0); d,sh=data(); val=d["val"][:96]
P=torch.cat([(lambda r:r[8][r[7]])(teach2(C,b)) for b in cut(random.Random(0).sample(d["talk"],384))]); mean,std=P.mean(0).cpu(),P.std(0).cpu()+1e-3
def tone(S,t,o=None):
    """pitch where the voice is loud: the level, and the movement over 1 and 4 frames"""
    i,p,mask,raw,dd,ix,x,fm,tg=t; e=(o[...,0]-tg[...,0]); v=tg[...,NH-1]; w=((v>v.masked_fill(~fm,-99).amax(1,keepdim=True)-3.5)&fm).float(); n=w.sum()
    g=lambda k:((e[:,k:]-e[:,:-k]).abs()*w[:,k:]*w[:,:-k]).sum()/n
    return (e.abs()*w).sum()/n,g(1)+g(4)
class One:
    def __init__(s,spec):
        s.name,a=spec.split(":"); a=[float(x) for x in a.split(",")]; c=dict(d=int(a[0]),ex=a[1],eb=int(a[2]),el=int(a[3]),db=int(a[4]),dl=int(a[5]),wbits=int(a[6]))
        s.S=Student(c,VOCAB,1,mean,std).to(dev); s.ps=list(s.S.parameters()); print(s.name,c,f"{sum(p.numel() for p in s.ps):,} parameters, about {s.S.size():,} bytes",flush=True)
        s.opt=torch.optim.AdamW([{"params":[p for p in s.ps if p.dim()>1],"weight_decay":.01},{"params":[p for p in s.ps if p.dim()<=1],"weight_decay":0.}],lr=2e-3,betas=(.9,.98)); s.ema=[p.detach().clone() for p in s.ps]
    def step(s,t,z,i):
        s.S.bits=int(z>.15)
        for g in s.opt.param_groups: g["lr"]=3e-3*(min(1,(i+1)/200)*(.5+.5*math.cos(math.pi*z))+.005)
        s.opt.zero_grad(set_to_none=True); keep=[]; real=M.dec; M.dec=lambda *a:(keep.append(real(*a)),keep[0])[1]; l=total(parts(s.S,t)); M.dec=real
        a,b=tone(s.S,t,keep[0]); (l+4*a+4*b).backward(); nn.utils.clip_grad_norm_(s.ps,1.); s.opt.step(); torch._foreach_lerp_(s.ema,[p.detach() for p in s.ps],1-min(.998,(i+1)/(i+51)))
    def swap(s):
        for p,e in zip(s.ps,s.ema): t=p.data.clone(); p.data.copy_(e); e.copy_(t)
    @torch.no_grad()
    def save(s,name):
        b=s.S.bits; s.S.bits=1; s.swap(); r=score(s.S); pack(s.S,f"{HERE}/{name}.bin",s.name); s.swap(); s.S.bits=b; return r
@torch.no_grad()
def score(S):
    R=[]
    for b in cut(val):
        t=teach2(C,b); i,p,mask,raw,dd,ix,x,fm,tg=t; vo=torch.zeros(len(i),dtype=torch.long,device=dev); h,_=S.encode(i,p,mask.float(),vo); R.append([y.item() for y in tone(S,t,dec(S,h,ix,x,fm,vo))])
    r=np.mean(R,0)*1200/math.log(2); return check(None,S,val)+f" | loud parts: pitch {r[0]:.0f} movement {r[1]:.0f}"
def old(f):
    S=load(f).to(dev)
    if S.v1.shape[0]>2: S.v1.data=S.v1.data[[MIO]*2]; S.v2.data=S.v2.data[[MIO]*2]
    print(os.path.basename(f),"|",score(S),flush=True)
if __name__=="__main__":
    for f in (V+"/mame/chibi-tts-looped-cnn.bin",HERE+"/m60.bin",HERE+"/c15.bin"): old(f)
    A=[One(s) for s in sys.argv[2:]]
    def stream():
        while True:
            bs=cut(random.sample(d["talk"],9000)+random.sample(d["wiki"],9000)+random.sample(sh["cut"],4000)+sh["replies"]*4); random.shuffle(bs); yield from bs
    st=stream(); t0=time.time(); nxt=60
    for i in range(steps):
        t=teach2(C,next(st))
        for s in A: s.step(t,i/steps,i)
        if time.time()-t0>nxt:
            for s in A: print(f"{(time.time()-t0)/60:5.1f} min step {i+1} {s.name} | {s.save(s.name+'-now')}",flush=True)
            nxt+=60 if nxt<180 else 600
    for s in A: print("end",s.name,"|",s.save(s.name),"| bytes",os.path.getsize(f"{HERE}/{s.name}.bin"),flush=True)
