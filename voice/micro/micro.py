"""The voice cut down: one voice (mio), Japanese only, taught by mame-tts's voice itself.
student.py is from mame-tts (shunmoridev, Apache-2.0), unchanged. The sentences (lines.pt, short.pt) are not included.
usage: micro.py NAME STEPS D EX EB EL DB DL BITS   -> NAME.bin (the engine reads it as it is)"""
import sys,os,json,struct,time,math,random
import numpy as np,torch,torch.nn as nn,torch.nn.functional as F
from student import Student,Q,q,NH,OUT
HERE=os.path.dirname(os.path.abspath(__file__)); V=HERE+"/.."; dev="mps"; MIO=1; VOCAB=56
HARD={2:1.0,3:.62,4:.36}
def load(path):
    b=open(path,"rb").read(); n=struct.unpack("<I",b[:4])[0]; h=json.loads(b[4:4+n]); at=4+n; sd={}
    for name,shape,bits,ax in h["t"]:
        N=math.prod(shape)
        if bits==16: v=np.frombuffer(b,"<f2",N,at).astype("f4").reshape(shape); at+=2*N
        else:
            sh=list(shape); sh[ax]=1; ns=math.prod(sh); s=np.frombuffer(b,"<f2",ns,at).astype("f4").reshape(sh); at+=2*ns
            nb=(N*bits+7)//8; u=np.unpackbits(np.frombuffer(b,np.uint8,nb,at),bitorder="little")[:N*bits].reshape(N,bits); at+=nb
            v=((u*(1<<np.arange(bits))).sum(1).reshape(shape)-(2**bits-1)/2).astype("f4")*s
        sd[name]=torch.from_numpy(np.array(v,dtype="f4"))
    m=Student(h["cfg"],sd["tok"].shape[0],sd["v1"].shape[0]); m.load_state_dict(sd); m.bits=0; return m
def pack(m,path,name):
    c=m.c; lay={"w1":(0,c["wbits"]),"w2":(0,c["wbits"]),"dw":(2,4),"tok":(1,4),"pit":(1,4),"dur":(0,4),"out":(0,4)}
    head={"cfg":{k:c[k] for k in("d","ex","eb","el","db","dl","wbits")},"name":name,"t":[]}; body=b""
    for n,p in m.state_dict().items():
        p=p.float().cpu(); ax,b=lay.get(n.split(".")[-2] if "." in n else n,(None,16))
        if n in("v1","v2"): p=p.expand(2,-1)   # the engine asks for voice number 1
        if ax is None: body+=p.numpy().astype("<f2").tobytes()
        else:
            s=p.pow(2).mean(ax,keepdim=True).sqrt()*HARD[b]+1e-8; half=2**(b-1); i=(torch.floor(p/s)+half).clamp(0,2*half-1).numpy().astype(np.uint8).ravel()
            body+=s.numpy().astype("<f2").tobytes()+np.packbits(((i[:,None]>>np.arange(b))&1).astype(np.uint8).ravel(),bitorder="little").tobytes()
        head["t"].append([n,list(p.shape),b,ax or 0])
    h=json.dumps(head,separators=(",",":")).encode(); open(path,"wb").write(struct.pack("<I",len(h))+h+body)
def lift(): 
    a=torch.arange(1,80).float(); g=lambda i:1/(1+i/4)
    return torch.cat((torch.tensor([2.]),g(a),g(torch.arange(1,17).float()),torch.full((2,),2**-.5))).to(dev),torch.cat((torch.tensor([2.]),g(torch.arange(1,32).float()),torch.full((4,),.5))).to(dev)
def pad(b,size=None):
    w=-(-max(len(i) for i,_ in b)//16)*16; x=np.zeros((2,len(b),w),np.int64)
    for r,(i,p) in enumerate(b): x[0,r,:len(i)]=i; x[1,r,:len(p)]=p
    n=np.array([len(i) for i,_ in b]); return torch.from_numpy(x[0]).to(dev),torch.from_numpy(x[1]).to(dev),torch.from_numpy(np.arange(w)[None]<n[:,None]).to(dev)
def frames(m,h,dur,L,voice,T):
    """Student.decode with a fixed length"""
    end=dur.cumsum(1); f=torch.arange(T,device=dev)[None].expand(len(h),T).contiguous(); ix=torch.searchsorted(end.contiguous(),f,right=True).clamp(max=dur.shape[1]-1)
    own=dur.gather(1,ix).clamp_min(1); off=(f-(end.gather(1,ix)-own)).float(); rel=(off+.5)/own
    return ix,torch.stack((rel,1-rel,torch.log1p(own.float())/4,torch.minimum(off,own-1-off).clamp(0,8)/8),-1),f<L[:,None]
def dec(m,h,ix,x,fm,voice):
    h=h.gather(1,ix[...,None].expand(-1,-1,h.shape[-1]))+x@m.pos+m.v2[voice][:,None]; h=m.dec((lambda y:y*torch.rsqrt(y.pow(2).mean(-1,keepdim=True)+1.2e-7))(h),fm.float(),m.B())
    return (h@q(m.out,4 if m.bits else 0)+m.outb)*m.std+m.mean
@torch.no_grad()
def teach(T,rows):
    i,p,mask=pad(rows); vo=torch.full((len(i),),MIO,device=dev); h,raw=T.encode(i,p,mask.float(),vo)
    on=(i==1)|(i==2)|(i==4)|(i>=8)|(raw[...,1]>0); d=torch.where(on&mask,raw[...,0].clamp(0,6).expm1().round().clamp_min(1),torch.zeros_like(raw[...,0])).long()
    L=d.sum(1); W=-(-int(L.max())//128)*128; ix,x,fm=frames(T,h,d,L,vo,W); return i,p,mask,raw,d,ix,x,fm,dec(T,h,ix,x,fm,vo)
WH=WN=None
def parts(S,t):
    global WH,WN
    if WH is None: WH,WN=lift()
    i,p,mask,raw,d,ix,x,fm,tg=t; vo=torch.zeros(len(i),dtype=torch.long,device=dev); h,dr=S.encode(i,p,mask.float(),vo); o=dec(S,h,ix,x,fm,vo); W=fm.float(); n=W.sum(); e=o-tg
    r=lambda y,w:((((y*w).pow(2).sum(-1)*.5+(y[...,0]*w[0]).pow(2)*.5+1e-5).sqrt())*W).sum()/n; need=(mask&(d>0)).float(); M=mask.float()
    return (r(e[...,1:1+NH],WH),r(e[...,1+NH:],WN),(e[...,0].abs()*W).sum()/n,((dr[...,0]-raw[...,0]).abs()*need).sum()/need.sum(),(F.binary_cross_entropy_with_logits(dr[...,1],raw[...,1].sigmoid(),reduction="none")*M).sum()/M.sum())
def total(l): a,b,h,ld,lp=l; return a+.7*b+6*h+ld+.3*lp
def cut(rows,B=48):
    rows=sorted(rows,key=lambda r:len(r[0])+random.random()*4); return [rows[k:k+B] for k in range(0,len(rows),B)]
def data(): d=torch.load(V+"/lines.pt"); s=torch.load(V+"/short.pt"); assert max(max(i) for k in d for i,_ in d[k])<VOCAB; return d,s
@torch.no_grad()
def check(T,S,rows):
    r=np.mean([[y.item() for y in parts(S,teach(T,b))] for b in cut(rows)],0); return f"voiced {r[0]*8.686:.2f} dB  noise {r[1]*8.686:.2f} dB  pitch {r[2]*1200/math.log(2)/1:.0f} cent  length {r[3]:.3f}"
if __name__=="__main__":
    name=sys.argv[1]; steps=int(sys.argv[2]); a=[float(x) for x in sys.argv[3:10]]; c=dict(d=int(a[0]),ex=a[1],eb=int(a[2]),el=int(a[3]),db=int(a[4]),dl=int(a[5]),wbits=int(a[6]))
    torch.manual_seed(0); random.seed(0); d,sh=data(); T=load(V+"/chibi-tts-looped-cnn.bin").to(dev).requires_grad_(False)
    S=Student(c,VOCAB,1,T.mean.cpu(),T.std.cpu()).to(dev); ps=list(S.parameters()); print(name,c,f"{sum(p.numel() for p in ps):,} parameters, about {S.size():,} bytes",flush=True)
    opt=torch.optim.AdamW([{"params":[p for p in ps if p.dim()>1],"weight_decay":.01},{"params":[p for p in ps if p.dim()<=1],"weight_decay":0.}],lr=2e-3,betas=(.9,.98)); ema=[p.detach().clone() for p in ps]
    def stream():
        while True:
            bs=cut(random.sample(d["talk"],9000)+random.sample(d["wiki"],9000)+random.sample(sh["cut"],4000)+sh["replies"]*4); random.shuffle(bs); yield from bs
    def swap():
        for p,e in zip(ps,ema): t=p.data.clone(); p.data.copy_(e); e.copy_(t)
    def ev(): b=S.bits; S.bits=1; swap(); r=check(T,S,d["val"]); swap(); S.bits=b; return r
    st=stream(); t0=time.time(); i=0; nxt=60
    while (z:=i/steps)<1:
        S.bits=int(z>.15)
        for g in opt.param_groups: g["lr"]=3e-3*(min(1,(i+1)/200)*(.5+.5*math.cos(math.pi*z))+.005)
        opt.zero_grad(set_to_none=True); total(parts(S,teach(T,next(st)))).backward(); nn.utils.clip_grad_norm_(ps,1.); opt.step(); i+=1; torch._foreach_lerp_(ema,[p.detach() for p in ps],1-min(.998,i/(i+50)))
        if time.time()-t0>nxt: nxt+=120; print(f"{(time.time()-t0)/60:4.1f} min step {i} | {ev()}",flush=True)
    swap(); S.bits=1; print("end | step",i,check(T,S,d["val"])); pack(S,f"{HERE}/{name}.bin",name); R=load(f"{HERE}/{name}.bin").to(dev); 
    import lzma; b=open(f"{HERE}/{name}.bin","rb").read(); print("read back |",check(T,R,d["val"])); print("bytes",len(b),"xz",len(lzma.compress(b,preset=9|lzma.PRESET_EXTREME)))
