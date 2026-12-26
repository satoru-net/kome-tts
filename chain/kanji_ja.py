"""Kanji numerals before a counter -> digits, so that the rules of numbers_ja.py read them (五階 -> 5階). Words that only look so stay."""
import re
import numbers_ja as N

ONE = {c: i for i, c in enumerate("〇一二三四五六七八九")}
# what may not follow a counter: with it the kanji belong to another word (三日月, 六本木, 一社会)
NOT = {
    "人": "前称物類三者暮", "月": "雨蠅晴光見面桂並給", "通": "りじうっ常信話行学勤", "本": "木松格当人来質社部", "日": "月市本向光和記常曜",
    "社": "祭会員長", "体": "育験制重力感系裁温内的", "代": "表理わ田官", "回": "りるっ帰転収答復路想線", "部": "分品屋長隊門族下活員首",
    "点": "検火灯滅在字", "着": "物用陸手実席くいるせ信替", "発": "表生見展売行電明言達射想車足", "店": "長員舗内頭", "席": "巻", "曲": "線がげ折",
    "度": "山胸合量外々", "号": "泣令", "名": "前古字人曲誉作所刺物詞称", "位": "置牌相階一", "台": "湾所風詞本地車無北",
    "分": "のかけ析野子割類解別裂布離配業岐校隊身断散担五しさすせ", "話": "しすさ題者術", "秒": "速針", "時": "代計期点刻々折給速差雨",
    "年": "越史齢配寄賀金貢季下上長", "番": "街館丁手組犬頭外", "階": "級段層堂", "件": "名", "等": "車し身分式高", "頭": "郡痛部脳文皮髪", "足": "先歩すりらし元跡音利",
    "才": "能覚", "巻": "きくい物頭末", "匹": "敵狼", "円": "形卓盤周滑高安陣筒環熟い谷山", "倍": "率", "個": "人性別室展体々",
    "停": "止電車滞戦学年泊", "章": "", "つ": "名編巴ん葉", "世紀": "後", "年生": "まきじれ", "兆": "し候",
}
BEFORE = "従正真っ精数何後同統唯均単随専無逸択画0123456789.,万億兆"
NUM = "〇一二三四五六七八九十百千万億兆"
RUN = re.compile(f"[{NUM}]+")


def value(s):
    """-> int, or None where the run is not one number"""
    if all(c in ONE for c in s):
        # one digit, or a year or the like written digit by digit; 二三 and 五六 mean 'two or three'
        return int("".join(str(ONE[c]) for c in s)) if (len(s) == 1 or len(s) >= 3) and s[0] != "〇" else None
    total = part = 0
    digit = None
    big, unit = 10 ** 16, 10 ** 4
    for c in s:
        if c in ONE:
            if digit is not None or c == "〇":
                return None
            digit = ONE[c]
        elif c in "十百千":
            u = {"十": 10, "百": 100, "千": 1000}[c]
            if u >= unit:
                return None
            part += (1 if digit is None else digit) * u
            digit, unit = None, u
        else:
            u = {"万": 10 ** 4, "億": 10 ** 8, "兆": 10 ** 12}[c]
            part += digit or 0
            if not part or u >= big:
                return None
            total += part * u
            part, digit, big, unit = 0, None, u, 10 ** 4
    return total + part + (digit or 0)


def digits(t):
    out, at = "", 0
    for m in RUN.finditer(t):
        s, rest, before = m.group(), t[m.end():], t[:m.start()]
        n = value(s)
        # 三分の一: both numbers
        lower = before.endswith("分の") and bool(re.search(f"[0-9{NUM}]分の$", before))
        upper = re.match(f"分の[0-9{NUM}]", rest) is not None
        unit = next((u for u in N.UNITS if rest.startswith(u)), None)
        ok = n is not None and before[-1:] not in tuple(BEFORE)
        if ok and not lower and not upper:
            ok = unit is not None and (rest[len(unit):][:1] == "" or rest[len(unit):][:1] not in NOT.get(unit, ""))
            if ok and unit == "つ":
                ok = len(s) == 1 and n > 0 and n < 10
            if ok and (s + unit in ("八代", "千歳", "千曲", "二本") and (s != "二" or rest[1:2] == "柳") or s[-1] == "千" and unit == "代"):
                ok = False
            if ok and s + unit == "一体" and before.endswith("三位"):
                ok = False
            if ok and s == "八" and unit == "分" and before.endswith("村"):
                ok = False
            if ok and s == "十" and unit == "分" and rest[1:2] not in ("前", "後", "間"):
                ok = False
        if ok:
            out += t[at:m.start()] + str(n)
            at = m.end()
    return out + t[at:]


if __name__ == "__main__":
    for line in """五階へ 5階へ
九月で 9月で
まる一年経つ まる1年経つ
三日月 三日月
六本木 六本木
十分な 十分な
二十分後 20分後
十分前 10分前
三分の一 3分の1
二人三脚 二人三脚
一人前 一人前
一九四五年 1945年
二三日 二三日
千二百円 1200円
三千五百万円 35000000円
同一人物 同一人物
第二回 第2回
四日市 四日市
二十一世紀 21世紀
一通り 一通り
八千代 八千代
一つ 1つ
二〇二六年十二月 2026年12月""".split("\n"):
        a, b = line.split()
        print("OK" if digits(a) == b else "NG", a, digits(a), b)
