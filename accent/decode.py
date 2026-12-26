"""The likeliest falls and boundaries with at most one fall in a phrase (Viterbi over: has the pitch fallen yet)."""
import torch
def decode(p):
    f=p[:,:2].log_softmax(-1).tolist(); b=p[:,2:5].log_softmax(-1).tolist(); n=len(f); S={0:(0.,None)}; back=[]
    for i in range(n):
        N={}
        for s,(v,_) in S.items():
            for a in (0,1):
                if a and s: continue
                for c in ((0,) if i==n-1 else (0,1,2)):
                    t=0 if c else (s or a); x=v+f[i][a]+(0 if i==n-1 else b[i][c])
                    if t not in N or x>N[t][0]: N[t]=(x,(s,a,c))
        back.append(N); S=N
    s=max(S,key=lambda k:S[k][0]); A=[];C=[]
    for N in reversed(back): s,a,c=N[s][1]; A.append(a); C.append(c)
    return A[::-1],C[::-1]
