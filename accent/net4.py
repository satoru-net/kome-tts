"""The accent model again, smaller: one block used several times, each time with its own scales. sizes = [D, loops, H, FF]"""
from net import *
class Loop(nn.Module):
    def __init__(s,D,H,FF,loops):
        super().__init__(); s.D,s.R=D,loops; s.mora=nn.Embedding(NM,E); s.word=nn.Embedding(H,E); s.start=nn.Embedding(4,E); s.mark=nn.Embedding(4,E); s.H=H
        s.inp=nn.Linear(3*E,D); s.qkv=nn.Linear(D,3*D,bias=False); s.o=nn.Linear(D,D,bias=False); s.conv=nn.Conv1d(D,D,7,padding=3,groups=D); s.a=nn.Linear(D,FF); s.b=nn.Linear(FF,D)
        s.g=nn.Parameter(torch.ones(loops*3+1,D)); s.c=nn.Parameter(torch.zeros(loops*3+1,D)); s.out=nn.Linear(D,7)
        p=torch.arange(1024)[:,None]*torch.exp(-math.log(10000)*torch.arange(0,D,2)/D); s.register_buffer("pos",torch.cat([p.sin(),p.cos()],1)*.3,persistent=False)
        for m in s.modules():
            if isinstance(m,nn.Embedding): nn.init.normal_(m.weight,std=.5)
        for m in (s.o,s.b): m.weight.data*=.5
    def n(s,x,i): return F.layer_norm(x,(s.D,))*s.g[i]+s.c[i]
    def forward(s,f):
        mask=f[...,1]>0; w=s.word(f[...,3]%s.H)+s.word(f[...,4]%s.H)+s.word(f[...,5]%s.H); B,T=mask.shape; h=s.D//32
        x=s.inp(torch.cat([s.mora(f[...,0]),w,s.start(f[...,1])+s.mark(f[...,2])],-1))+s.pos[:T]; am=mask[:,None,None,:]
        for r in range(s.R):
            q,k,v=s.qkv(s.n(x,3*r)).view(B,T,3,h,32).permute(2,0,3,1,4)
            x=x+s.o(F.scaled_dot_product_attention(q,k,v,attn_mask=am).transpose(1,2).reshape(B,T,s.D))
            x=x+s.conv((s.n(x,3*r+1)*mask[...,None]).transpose(1,2)).transpose(1,2)
            x=x+s.b(F.gelu(s.a(s.n(x,3*r+2))))
        return s.out(s.n(x,3*s.R))
def pack(net,path,sizes):
    head=[];body=b""
    own=dict(net.named_modules())
    for n,m in list(own.items()):
        if "parametrizations" in n: continue
        ps=[("weight",getattr(m,"weight",None)),("bias",getattr(m,"bias",None))] if n else [("g",net.g),("c",net.c)]
        for k,p in ps:
            if p is None: continue
            p=p.detach().float().cpu()
            if n and k=="weight" and big(m):
                c,s=codes(p); c=(c+8).to(torch.uint8).numpy().reshape(-1); d=(c[::2]|c[1::2]<<4).tobytes()+s.numpy().astype("<f2").tobytes(); t=4
            else: d=p.numpy().astype("<f2").tobytes(); t=16
            head.append([(n+"." if n else "")+k,t,list(p.shape)]); body+=d
    j=json.dumps({"sizes":sizes,"t":head},separators=(",",":")).encode(); open(path,"wb").write(b"CMA2"+struct.pack("<I",len(j))+j+body)
def unpack(path):
    b=open(path,"rb").read(); n=struct.unpack("<I",b[4:8])[0]; at=8+n; st={}; J=json.loads(b[8:at])
    for name,t,shape in J["t"]:
        N=math.prod(shape)
        if t==4:
            c=np.frombuffer(b,np.uint8,N//2,at); at+=N//2; s=np.frombuffer(b,"<f2",N//32,at).astype("f4"); at+=N//16
            v=np.stack([c&15,c>>4],1).reshape(-1,32).astype("f4")-8; v=v*s[:,None]
        else: v=np.frombuffer(b,"<f2",N,at).astype("f4"); at+=2*N
        st[name]=torch.from_numpy(v.reshape(shape).copy())
    D,R,H,FF=J["sizes"]; net=Loop(D,H,FF,R); net.load_state_dict(st); return net.eval()
