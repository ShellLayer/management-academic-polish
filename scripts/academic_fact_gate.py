"""Read-only, conservative protection check for academic polishing.

Not a detector, a proof of meaning, or a substitute for source verification.
"""
import argparse
import collections
import json
import re
import sys
import unicodedata
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

if __package__:
    from .review_signals import signals
else:
    from review_signals import signals

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
NUMBER = r"[+\-−–－]?\s*(?:(?:\d{1,3}(?:[,，]\d{3})+|\d+)(?:\.\d+)?|\.\d+)(?:[eE][+\-−]?\d+)?"
PATTERNS = [
    ("math", r"\$\$[\s\S]*?\$\$|(?<!\$)\$[^\n$]+\$|\\\([^\n]+?\\\)|\\\[[\s\S]+?\\\]"),
    ("quoted", r"“[^”\n]+”|‘[^’\n]+’|(?<![\w])\"[^\"\n]+\""),
    ("doi_url", r"https?://[^\s，。；]+|10\.\d{4,9}/[-._;()/:A-Za-z0-9]+"),
    ("citation", r"[@][A-Za-z0-9_:.\-]+|[\[【]\s*\d+(?:\s*[,，;；–—\-]\s*\d+)*\s*[\]】]|(?:[\u4e00-\u9fff]{2,8}(?:等|和[\u4e00-\u9fff]{2,5})?|[A-Z][A-Za-z'’\-]+(?:\s+et\s+al\.)?)\s*[（(]\s*(?:19|20)\d{2}[a-z]?\s*[）)]|[（(][^）)\n]{0,80}?(?:19|20)\d{2}[a-z]?[^）)\n]{0,40}[）)]"),
    ("project_id", r"(?<![A-Za-z0-9])\d{2}[A-Z]{3,6}\d{3,5}(?![A-Za-z0-9])"),
    ("label", r"(?:表|图|模型|列|假设|附表|附图|Table|Figure|Model|Hypothesis)\s*[A-Za-z]?\s*\d+(?:[.\-–－]\d+)*(?:\s*[a-zA-Z])?|(?<![A-Za-z0-9_])H\d+[a-z]?(?![A-Za-z0-9_])"),
    ("statistic", r"(?i)(?:p(?:[- ]?value)?|β|beta|coef(?:ficient)?|t|z|F|R[²2]|N|n|OR|RR|HR|Wald)\s*(?:[（(][^）)\n]{1,30}[）)])?\s*[<>=≤≥≈]\s*" + NUMBER + r"|(?:\d{1,3}(?:\.\d+)?)\s*%\s*(?:CI|置信区间)\s*[\[（(]\s*" + NUMBER + r"\s*[,，;；]\s*" + NUMBER + r"\s*[\]）)]"),
    ("count", r"(?<![第零一二三四五六七八九十百千万亿两\d.+−-])(?:[一二三四五六七八九两]?十[一二三四五六七八九]?|[一二三四五六七八九两]|\d{1,2})\s*(?:批|组|轮|场|期|届|套|份)"),
    ("number", NUMBER + r"(?:\s*[%％‰]|\s*(?:个百分点|百分比|万元|亿元|元|年|月|日|个|家|人|次|项|篇|万|亿|倍|星号|\*{1,3}))?"),
]
COMPILED = [(k, re.compile(p)) for k,p in PATTERNS]

def norm(s):
    return re.sub(r"\s+", "", unicodedata.normalize("NFKC", s)).replace("−", "-").replace("–", "-")

# Only simple unit-bearing counts below 100. Keep ranges, years, signs and
# protected quotations intact. Never rewrite the supplied document.
DIGITS = {c: str(i) for i,c in enumerate("零一二三四五六七八九")}
DIGITS["两"] = "2"
APPROX = re.compile(r"(?:约(?:有)?\s*(\d+(?:\.\d+)?)\s*|(?<![\d.])(\d+(?:\.\d+)?)\s*(?=(?:位|人|名|家|项|个|份|批)\s*左右))(位|人|名|家|项|个|份|批)")


def count_token(token):
    n, unit = token[:-1], token[-1]
    if "十" in n:
        a, b = n.split("十")
        n = DIGITS.get(a, "1") + DIGITS.get(b, "0")
    return DIGITS.get(n, n) + unit


def counters(text, terms):
    # Mask matched spans to avoid duplicate extraction; terms get separate check.
    out = collections.Counter()
    masked = text
    for kind, pattern in COMPILED:
        for m in pattern.finditer(masked):
            token = norm(m.group())
            if kind == "count":
                token = count_token(token)
            elif kind == "label":
                token = re.sub(r"^假设(?=H\d)", "", token)
            elif kind == "citation":
                token = re.sub(r"^(?:本文|本研究)(?=参考|参照|借鉴|依据)", "", token)
            if token:
                out[(kind, token)] += 1
        masked = pattern.sub(lambda m: " " * len(m.group()), masked)
    for m in APPROX.finditer(text):
        out[("approximate", (m[1] or m[2]) + m[3])] += 1
    for term in terms:
        if term:
            out[("term", term)] += len(re.findall(re.escape(term), text))
    return +out

def read_document(path):
    if path.suffix.lower() in {".md", ".txt"}:
        s = path.read_text(encoding="utf-8-sig")
        return [p.strip() for p in re.split(r"\n\s*\n", s) if p.strip()], "text"
    if path.suffix.lower() == ".docx":
        with zipfile.ZipFile(path) as z:
            root = ET.fromstring(z.read("word/document.xml"))
        return ["".join(t.text or "" for t in p.iter(W+"t")) for p in root.iter(W+"p") if any((t.text or "").strip() for t in p.iter(W+"t"))], "docx"
    raise ValueError("Only .md, .txt and .docx are supported")

def to_rows(counts):
    return [{"kind": k, "value": v, "count": n} for (k,v),n in sorted(counts.items()) if n > 0]

def compare(before, after, terms=()):
    bc = [counters(p, terms) for p in before]
    ac = [counters(p, terms) for p in after]
    btot, atot = sum(bc, collections.Counter()), sum(ac, collections.Counter())
    differences = []
    for i in range(max(len(bc), len(ac))):
        b = bc[i] if i < len(bc) else collections.Counter()
        a = ac[i] if i < len(ac) else collections.Counter()
        if b != a:
            differences.append({"paragraph": i+1, "missing":to_rows(b-a), "added":to_rows(a-b)})
    literal = not differences and len(before) == len(after)
    warnings = []
    for i, (left, right) in enumerate(zip(before, after), 1):
        flags = signals(left, right)
        if flags:
            warnings.append({"paragraph": i, "rules": flags})
    result = {"passed": literal and not warnings, "literal_match": literal,
              "review_flags": warnings,
              "paragraph_count_before":len(before), "paragraph_count_after":len(after),
              "protected_items_before":sum(btot.values()),"protected_items_after":sum(atot.values()),
              "global_missing":to_rows(btot-atot),"global_added":to_rows(atot-btot),
              "paragraph_differences":differences,
              "scope":"Protected counts and placement plus heuristic review cues. Check claims, evidence and formatting separately."}
    return result

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("before", type=Path); p.add_argument("after", type=Path)
    p.add_argument("--term", action="append", default=[])
    a=p.parse_args()
    try:
        b,btype=read_document(a.before); c,ctype=read_document(a.after)
        if btype!=ctype: raise ValueError("Compare like document types")
        r=compare(b,c,a.term)
    except (OSError, ValueError, ET.ParseError, zipfile.BadZipFile, KeyError) as e:
        print(json.dumps({"passed":False,"error":str(e)},ensure_ascii=False))
        return 2
    print(json.dumps(r,ensure_ascii=False,indent=2))
    return 0 if r["passed"] else 1

if __name__ == "__main__":
    sys.exit(main())
