"""A number in digits and the counter after it -> [(surface, katakana)], with their sound changes."""
D=["ゼロ","イチ","ニ","サン","ヨン","ゴ","ロク","ナナ","ハチ","キュウ"]; J="〇一二三四五六七八九"
CUT={"イチ":"イッ","ロク":"ロッ","ハチ":"ハッ","ジュウ":"ジュッ","ヒャク":"ヒャッ","ビャク":"ビャッ","ピャク":"ピャッ"}
def cut(k,which):
    for a in which:
        if k.endswith(a): return k[:-len(a)]+CUT[a]
    return k
ISTC=("イチ","ハチ","ジュウ"); KH=ISTC+("ロク","ヒャク","ビャク","ピャク")
K={"回":"カイ","個":"コ","件":"ケン","階":"カイ","軒":"ケン","か月":"カゲツ","カ月":"カゲツ","ヶ月":"カゲツ","ヵ月":"カゲツ","か所":"カショ","カ所":"カショ","ヶ所":"カショ","箇所":"カショ","か国":"カコク","カ国":"カコク","曲":"キョク","巻":"カン","回目":"カイメ","キロ":"キロ","個所":"カショ","階建て":"カイダテ","か条":"カジョウ"}
S={"冊":"サツ","歳":"サイ","才":"サイ","週間":"シュウカン","週":"シュウ","世紀":"セイキ","席":"セキ","隻":"セキ","種類":"シュルイ","章":"ショウ","センチ":"センチ","セット":"セット","足":"ソク","頭":"トウ","点":"テン","着":"チャク","丁目":"チョウメ","トン":"トン","通":"ツウ","社":"シャ","周年":"シュウネン","体":"タイ","店":"テン","等":"トウ","パーセント":"パーセント","%":"パーセント","ページ":"ページ","ポイント":"ポイント","停":"テイ","兆":"チョウ"}
Hh={"本":("ホン","ポン","ボン"),"匹":("ヒキ","ピキ","ビキ"),"杯":("ハイ","パイ","バイ"),"分":("フン","プン","プン"),"分間":("フンカン","プンカン","プンカン"),"泊":("ハク","パク","パク"),"発":("ハツ","パツ","パツ"),"票":("ヒョウ","ピョウ","ビョウ"),"分後":("フンゴ","プンゴ","プンゴ"),"分前":("フンマエ","プンマエ","プンマエ")}
P={"円":("エン",{4:"ヨ"}),"年":("ネン",{4:"ヨ"}),"年間":("ネンカン",{4:"ヨ"}),"年生":("ネンセイ",{4:"ヨ"}),"時":("ジ",{4:"ヨ",7:"シチ",9:"ク"}),"時間":("ジカン",{4:"ヨ",9:"ク"}),"時半":("ジハン",{4:"ヨ",7:"シチ",9:"ク"}),"月":("ガツ",{4:"シ",7:"シチ",9:"ク"}),"人":("ニン",{4:"ヨ"}),"番":("バン",{}),"番目":("バンメ",{}),"度":("ド",{}),"台":("ダイ",{}),"枚":("マイ",{}),"秒":("ビョウ",{}),"号":("ゴウ",{}),"名":("メイ",{}),"倍":("バイ",{}),"位":("イ",{}),"代":("ダイ",{}),"部":("ブ",{}),"話":("ワ",{}),"km":("キロメートル",{}),"メートル":("メートル",{}),"グラム":("グラム",{}),"日":("ニチ",{}),"日間":("ニチカン",{})}
DAY=dict(zip([1,2,3,4,5,6,7,8,9,10,14,20,24],"ツイタチ フツカ ミッカ ヨッカ イツカ ムイカ ナノカ ヨウカ ココノカ トオカ ジュウヨッカ ハツカ ニジュウヨッカ".split()))
TSU=[None]+"ヒトツ フタツ ミッツ ヨッツ イツツ ムッツ ナナツ ヤッツ ココノツ".split()
UNITS=sorted([*K,*S,*Hh,*P,"つ"],key=len,reverse=True)
def small(n):
    out=[]
    for u,k,r,sp in ((1000,"千","セン",{3:"サンゼン",8:"ハッセン"}),(100,"百","ヒャク",{3:"サンビャク",6:"ロッピャク",8:"ハッピャク"}),(10,"十","ジュウ",{})):
        q,n=divmod(n,u)
        if q: out.append(((J[q] if q>1 else "")+k,sp.get(q,(D[q] if q>1 else "")+r)))
    if n: out.append((J[n],D[n]))
    return out
def whole(n):
    if n==0: return [("〇","ゼロ")]
    out=[]
    for u,k,r in ((10**12,"兆","チョウ"),(10**8,"億","オク"),(10**4,"万","マン"),(1,"","")):
        q,n=divmod(n,u)
        if q:
            p=small(q)
            if k=="兆": p[-1]=(p[-1][0],cut(p[-1][1],ISTC))
            out+=[("一千","イッセン")] if k and q==1000 else p
            if k: out.append((k,r))
    return out
def read(digits,frac,rest,after_month=False):
    """-> ([(surface, kana)], how many characters of ``rest`` the counter took)"""
    digits=digits.replace(",","")
    if (len(digits)>1 and digits[0]=="0") or len(digits)>16: return [(J[int(c)],D[int(c)]) for c in digits],0
    n=int(digits); p=whole(n); unit=next((u for u in UNITS if rest.startswith(u)),None)
    if frac:
        p[-1]=(p[-1][0],cut(p[-1][1],ISTC)); p.append(("点","テン")); p+=[(J[int(c)],D[int(c)]) for c in frac[1:]]
        if unit in("つ","日","月","時","人"): unit=None
    if not unit: return p,0
    if unit=="分" and rest[1:2]=="の" and rest[2:3].isdigit() and not frac: return p+[("分","ブン")],1
    w,k=p[-1]; last=n%10 if not frac else int(frac[-1]); L=len(unit); setl=lambda s:p.__setitem__(-1,(w,s))
    if unit=="つ": return ([(J[n]+"つ",TSU[n])],1) if 0<n<10 else (p,0)
    if unit in("日","日間") and n in DAY and not frac:
        if n==1 and not after_month: return [("一","イチ"),(unit,"ニチ"+"カン"*(L>1))],L
        return [(p[-1][0] if len(p)==1 else "".join(a for a,_ in p),DAY[n][:-1]),("日",DAY[n][-1]+"カン"*(L>1))],L
    if unit=="人" and n in(1,2): return [(J[n]+"人",("ヒトリ","フタリ")[n-1])],1
    if unit in("歳","才") and n==20: return [("二十歳","ハタチ")],1
    if unit in K:
        setl(cut(k,KH)); r=K[unit]
        if last==3 and unit in("階","軒","階建て"): r="ガ"+r[1:] if r[0]=="カ" else "ゲ"+r[1:]
    elif unit in S: setl(cut(k,ISTC)); r=S[unit]; r="ゾク" if unit=="足" and last==3 else r
    elif unit in Hh:
        h,pp,b=Hh[unit]; c=cut(k,KH); r=pp if c!=k else b if k[-2:] in("サン","ゼン","セン","マン") else pp if last==4 and unit[0] in"分泊発" else h; setl(c)
    else:
        r,sp=P[unit]
        if last in sp and not frac: setl(sp[last])
    return p+[(unit,r)],L
if __name__=="__main__":
    import re
    for t,want in [l.split() for l in """1200円 センニヒャクエン
30分 サンジュップン
4分 ヨンプン
3本 サンボン
8本 ハッポン
9時 クジ
7時 シチジ
14日 ジュウヨッカ
26日 ニジュウロクニチ
1人 ヒトリ
4人 ヨニン
20歳 ハタチ
3階 サンガイ
6階 ロッカイ
100冊 ヒャクサツ
100回 ヒャッカイ
3.5度 サンテンゴド
1473年 センヨンヒャクナナジュウサンネン
12000円 イチマンニセンエン
10000000円 イッセンマンエン
5つ イツツ
0時 ゼロジ
2009年 ニセンキュウネン
10% ジュッパーセント
300匹 サンビャッピキ
1000本 センボン
090 ゼロキュウゼロ""".split("\n")]:
        m=re.match(r"([\d,]+)(\.\d+)?(.*)",t); p,n=read(m[1],m[2],m[3]); g="".join(k for _,k in p); print("OK " if g==want and n==len(m[3]) else "NG ",t,g,want if g!=want else "")
