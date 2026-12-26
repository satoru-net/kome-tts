"""Polite endings carry their own fall: マ'ス マ'シタ マセ'ン マショ'ウ. Put it where a phrase has none."""
import re
TAIL = "(?:カ|ガ|ネ|ヨ|ヨネ|カネ|カラ|ノデ|ケド|ケレド|ト|シ)?$"
RULES = [
    re.compile("(?<=..マショ)(?=ウ" + TAIL + ")"),
    re.compile("(?<=..マセ)(?=ン(?:デシタ)?" + TAIL + ")"),
    re.compile("(?<=..マ)(?=(?:ス|シタ|シテ)" + TAIL + ")"),
]


def polite(reading):
    out = []
    for part in re.split("([/_])", reading):
        if "'" not in part:
            for rule in RULES:
                m = rule.search(part)
                if m:
                    part = part[:m.start()] + "'" + part[m.start():]
                    break
        out.append(part)
    return "".join(out)
