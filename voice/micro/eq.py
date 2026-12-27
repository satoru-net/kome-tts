"""usage: eq.py IN OUT GAIN_DB*8 : the voice with a fixed tone curve added to its stored mean (no byte added)"""
import sys; from micro import *
at=[(100,500),(500,1000),(1000,2000),(2000,3000),(3000,4500),(4500,6000),(6000,8000),(8000,11000)]
S=load(sys.argv[1]+".bin"); g=[float(x) for x in sys.argv[3:11]]; assert len(g)==8
f=np.linspace(0,12000,2049); G=np.interp(f,[(a+b)/2 for a,b in at],g)*math.log(10)/20
c=lambda i:(np.trapezoid if hasattr(np,"trapezoid") else np.trapz)(G*np.cos(math.pi*i*f/12000),f)/12000*(1 if i==0 else 2)*math.exp(-(i/16)**2)
lift1=lambda i:2. if i==0 else 1/(1+i/4)
for i in range(32): S.mean[1+i]+=c(i)/lift1(i); S.mean[99+i]+=c(i)/lift1(i)
S.c["wbits"]=int(S.c["wbits"])
# only the 16-bit `mean` changes; the packed weights are copied as they are
b=bytearray(open(sys.argv[1]+".bin","rb").read()); n=struct.unpack("<I",b[:4])[0]; h=json.loads(b[4:4+n]); p=4+n
for name,shape,bits,ax in h["t"]:
    N=math.prod(shape)
    if bits==16:
        if name=="mean": b[p:p+2*N]=S.mean.numpy().astype("<f2").tobytes()
        p+=2*N
    else: sh=list(shape); sh[ax]=1; p+=2*math.prod(sh)+(N*bits+7)//8
assert p==len(b); open(sys.argv[2]+".bin","wb").write(b)
