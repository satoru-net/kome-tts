"""Text -> words with their readings: the system's tokenizer, with numbers, English and frequent mistakes put right."""
import os,sys,re,json
sys.path[:0]=[os.path.expanduser("~/jmini-tts/accent"),os.path.dirname(os.path.abspath(__file__))]
import feat; from feat import norm,tokens
import numbers_ja as N, kanji_ja
KANJI=True
HERE=os.path.dirname(os.path.abspath(__file__))
NAMES=dict(zip("ABCDEFGHIJKLMNOPQRSTUVWXYZ","エー ビー シー ディー イー エフ ジー エイチ アイ ジェー ケー エル エム エヌ オー ピー キュー アール エス ティー ユー ブイ ダブリュー エックス ワイ ゼット".split()))
NUM=re.compile(r"(\d{1,3}(?:,\d{3})+(?!\d)|\d+)(\.\d+)?")
FIX=json.load(open(HERE+"/fix.json")) if os.path.exists(HERE+"/fix.json") else {}
def pieces(t):
    """-> [text or [(surface, kana)] of a number]"""
    t=re.sub("[A-Za-z]",lambda m:NAMES[m.group().upper()],norm(t).strip()); t=kanji_ja.digits(t) if KANJI else t; out=[]; at=0
    for m in NUM.finditer(t):
        if m.start()<at: continue
        out.append(t[at:m.start()]); p,n=N.read(m[1],m[2],t[m.end():],t[:m.start()].endswith("月")); out.append(p); at=m.end()+n
    return t,out+[t[at:]]
def fix(ws,table=None):
    table=FIX if table is None else table; out=[]
    for i,(w,k) in enumerate(ws):
        p=ws[i-1][0] if i else ""; n=ws[i+1][0] if i+1<len(ws) else ""
        out.append((w,table.get(f"{p}|{w}|") or table.get(f"|{w}|{n}") or table.get(f"|{w}|") or k))
    return out
NEW=set("大阪 横浜 神戸 富士 青森 函館 山口 倉敷 岩国 白河 花巻 尾道 丸子 高岡 八代 鳥栖 玉名 水俣 木場 小岩 御徒町 三郷 座 松戸 浦安 開地 庁舎 学期 年度 商品 機能 製品 幹線 生活 体制 政権 事業".split())
def join(ws):
    """新 and the name after it are one word to the ear (シンオオサカ)"""
    out=[]
    for w,k in ws:
        if out and out[-1][0]=="新" and w in NEW: out[-1]=("新"+w,out[-1][1]+k)
        else: out.append((w,k))
    return out
def words(texts,fixed=True):
    """-> [(prepared text, [(surface, kana)])]"""
    ps=[pieces(t) for t in texts]; flat=[x for _,p in ps for x in p if isinstance(x,str) and x]; got=iter(tokens(flat) if flat else [])
    out=[]
    for t,p in ps:
        ws=[]
        for x in p:
            if not isinstance(x,str): ws+=x
            elif x: ws+=[tuple(y.split("\x1f")) for y in next(got).split("\x1e")]
        out.append((t,join(fix(ws)) if fixed else ws))
    return out
def row(ws): return "\x1e".join(w+"\x1f"+k for w,k in ws)
