"""As micro.py, but taught by chibi-tts itself (the way of mame-tts's own training/chibi-tts-looped-cnn/train.py).
usage: micro2.py NAME STEPS D EX EB EL DB DL BITS | micro2.py compare FILE..."""
import sys,os,json
sys.path.insert(0,os.path.expanduser("~/pokka_ios/src-chibi-tts/src"))
import micro as M; from micro import *
from safetensors.torch import load_file
from chibi_tts import infer as I; from chibi_tts.config import Config; from chibi_tts.model import ChibiTTS
def chibi():
    card=json.load(open(V+"/teacher/config.json")); n=Config.__dataclass_fields__; m=ChibiTTS(Config.from_dict({k:v for k,v in card.items() if k in n})); m.load_state_dict(load_file(V+"/teacher/model.safetensors")); return m.to(dev).eval().requires_grad_(False)
@torch.no_grad()
def teach2(m,rows):
    i,p,mask=pad(rows); n=mask.sum(1); vo=torch.full((len(i),),MIO,device=dev); v=m.vocoder
    with torch.autocast(dev,torch.bfloat16): h,mk=I.encode(m,i,p,vo,n); raw=m.duration(h,mk).float(); d=I.durations(m,h,mk,i,1.); fr,fm,_=I.expand(m,h,d,mk,vo); ph,pr=I.prosody(m,fr,fm,i,d,1.); a=I.acoustic(m,ph,pr,fm)
    a=a.float(); t=torch.cat((pr[...,:1].float().clamp(-2,1.8),v.harmonic(a),v.noise(a)),-1); d=d.long(); L=d.sum(1); W=-(-int(L.max())//128)*128
    f=torch.arange(W,device=dev)[None].expand(len(i),W).contiguous(); end=d.cumsum(1); ix=torch.searchsorted(end.contiguous(),f,right=True).clamp(max=d.shape[1]-1)
    own=d.gather(1,ix).clamp_min(1); off=(f-(end.gather(1,ix)-own)).float(); rel=(off+.5)/own; x=torch.stack((rel,1-rel,torch.log1p(own.float())/4,torch.minimum(off,own-1-off).clamp(0,8)/8),-1)
    t=t[:,:W]; t=F.pad(t,(0,0,0,W-t.shape[1])); return i,p,mask,raw,d,ix,x,f<L[:,None],t
if __name__=="__main__":
    C=chibi(); M.teach=lambda T,rows: teach2(C,rows)
    if sys.argv[1]=="compare":
        d=torch.load(V+"/lines.pt")["val"][:96]; 
        for f in sys.argv[2:]:
            S=load(f).to(dev); nv=S.v1.shape[0]
            if nv>2: S.v1.data=S.v1.data[[MIO]*2]; S.v2.data=S.v2.data[[MIO]*2]   # its voice number 1 is mio
            print(os.path.basename(f),"against chibi-tts |",check(None,S,d),flush=True)
        sys.exit()
    # mean and spread of the settings, from chibi-tts; the rest is micro.py's own course
    d,_=data(); P=torch.cat([(lambda r:r[8][r[7]])(teach2(C,b)) for b in cut(random.Random(0).sample(d["talk"],192))]); real=M.load
    def first(path):
        m=real(path)
        if path.endswith("chibi-tts-looped-cnn.bin"): m.mean=P.mean(0).cpu(); m.std=P.std(0).cpu()+1e-3
        return m
    src=open(HERE+"/micro.py").read().split('if __name__=="__main__":\n')[1]; g=dict(vars(M)); g.update(load=first,teach=M.teach); exec(compile("if 1:\n"+src,"micro.py","exec"),g)
