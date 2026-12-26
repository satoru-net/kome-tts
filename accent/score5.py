"""Agreement with the teacher on the held-out sentences, as the iPhone and Windows cut them. usage: score5.py NAME ..."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import net4,net,numpy as np,torch
from decode import decode
H=os.path.dirname(os.path.abspath(__file__)); z=np.load(H+"/data-os.npz"); f,l,o,n=z["f"][:200000],z["l"][:200000],z["off"],int(z["nv"])
for name in sys.argv[1:]:
    m=net.load(H+"/accent.bin") if name=="now" else net4.unpack(f"{H}/{name}.bin"); r=[]
    for a in (0,n//2):
        ok=t=s=0
        for i in range(a,a+500):
            x=f[o[i]:o[i+1]].astype(np.int64); y=l[o[i]:o[i+1]].astype("f4")
            with torch.no_grad(): p=m(torch.from_numpy(x)[None])[0]
            F,B=decode(p); g=[u==v and w==q for u,v,w,q in zip(F,y[:,:2].argmax(1),B,y[:,2:5].argmax(1))]; ok+=sum(g); t+=len(g); s+=all(g)
        r.append(f"拍 {ok/t:.2%} 文 {s/5:.1f}%")
    print(name,"iPhone",r[0],"| Windows",r[1],flush=True)
