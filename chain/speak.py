"""The whole small way: system reading + rules -> accent.bin -> voice.bin. usage: speak.py  (renders the 15 sentences)"""
import os,sys,re,time
sys.path[:0]=[os.path.expanduser("~/jmini-tts/voice"),os.path.dirname(os.path.abspath(__file__))]
import front as FR
from vnet import *
import net4 as AN; from decode import decode; from ending import polite
from chibi_yomi.text import assemble,layer1,BOUNDARIES
R=FR.HERE+"/.."
class Tiny:
    def __init__(s): s.a=AN.unpack(R+"/accent/accent.bin")
    def read(s,text):
        t,ws=FR.words([text])[0]; f,m=FR.feat.features(FR.row(ws))
        with torch.no_grad(): p=s.a(torch.from_numpy(f.astype(np.int64))[None])[0]
        y=polite(assemble(m,*decode(p),BOUNDARIES))
        return t,y,[bool(x) for x in p[:,5:7].argmax(-1).tolist()]
    def speak(s,text):
        w=[]
        for n,one in enumerate(X.sentences(X.finished(text))):
            t,y,l=s.read(one); _,ids,p=X.model_input(*layer1(t,y,l)); w.append(I.utterance(s.v,list(ids),list(p),"mio",seed=n)[0])
        return I.limit_peak(torch.cat(w)).numpy()
if __name__=="__main__":
    import soundfile as sf
    T=Tiny(); L=re.search(r'T = """(.*?)"""',open(os.path.expanduser("~/pokka_ios/compare.py")).read(),re.S).group(1).split("\n"); out=R+"/listen"; gap=np.zeros(12000,"f4"); both=[]
    for n,l in enumerate(L,1):
        print(n,l,"->",T.read(l)[1]); a=T.speak(l); sf.write(f"{out}/all-{n}.wav",a,24000); b,_=sf.read(f"{out}/now-{n}.wav",dtype="float32"); both+=[b,gap,a,gap,gap]
    sf.write(out+"/compare-now-then-all-tiny.wav",np.concatenate(both),24000)
    print("bytes",{k:os.path.getsize(R+k) for k in("/accent/accent.bin","/voice/voice.bin","/chain/fix.json")})
