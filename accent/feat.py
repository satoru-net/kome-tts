"""Sentences -> what the accent model sees of each mora: the mora, word start, the mark after it, three hashes of its word."""
import os, re, subprocess, sys, unicodedata, zlib
import numpy as np
sys.path.insert(0, os.path.expanduser("~/chibi_mini"))
import model_mini
from chibi_yomi.text import split_moras, MORAS, ONE, TWO
HERE=os.path.dirname(os.path.abspath(__file__)); H=3072
MI={m:i for i,m in enumerate(MORAS)}; BAD=re.compile("[^ァ-ヺー]"); GOOD=set(ONE)|set(TWO)|{"ー"}
h=lambda s:zlib.crc32(s.encode())%H
def norm(t): return unicodedata.normalize("NFKC",t).replace("\n"," ")
def tokens(texts):
    r=subprocess.run([os.environ.get("OSTOK",HERE+"/ostok")],input="\n".join(texts)+"\n",capture_output=True,text=True,check=True).stdout.split("\n")[:-1]
    assert len(r)==len(texts); return r
def features(row, cache={}):
    """-> (n,6) uint16 array [mora, start, mark, h word, h first, h last], moras"""
    out=[]; names=[]
    for tok in row.split("\x1e"):
        w,_,k=tok.partition("\x1f"); k=BAD.sub("",k)
        got=cache.get(tok)
        if got is None:
            ms=[m for m in split_moras(k) if m in GOOD]; got=(ms,h(w),h("^"+w[:1]),h("$"+w[-1:]))
            if len(cache)<300000: cache[tok]=got
        ms,a,b,c=got
        if not ms:
            if out and w.strip(): out[-1][2]=1 if w[0] in "、," else 2 if w[0] in "。.!?！？" else max(out[-1][2],3)
            continue
        if not out and ms[0]=="ー": ms=ms[1:]
        for j,m in enumerate(ms): out.append([MI[m],1+(j==0),0,a,b,c]); names.append(m)
    return np.array(out,dtype=np.uint16).reshape(-1,6),names
