"""A few sentences through the iPhone's tokenizer with the table in use."""
import os, sys
R = os.path.expanduser("~/jmini-tts/")
os.environ.setdefault("OSTOK", R + "ios/sim/run.sh")
sys.path.insert(0, R + "chain")
import front as FR
T = """五階の会議室で、九月二十日の三時から、一杯だけコーヒーを飲みました。
1杯、2杯、3杯、6杯、10杯。
20歳の誕生日、二十歳になる。
木曜日、こんにちは。今日は晴れです。
一人で二人分、七人、四人、三分の一、3分の2。
荒川と利根川の近くの町。
新大阪まで1,200円です。
川が流れる。家に帰る。町に行く。人が多い。
三日月、六本木、一人暮らし、大きな家。
後で行った。その後、辛い思いをした。""".split("\n")
for t, ws in FR.words(T):
    print(t, "\n   ", " ".join(k or w for w, k in ws))
