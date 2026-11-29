# -*- coding: utf-8 -*-
"""
从已下载的 kmath 试卷 HTML 中再抽取一批可用客观题（用于补足 1200 题）。

用法：
    uv run --with beautifulsoup4 python scripts/extract_extra.py list 60
"""
import re
import sys
import json
import glob
import os

from bs4 import BeautifulSoup

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAPERS = r"C:\temp_math\papers"
OUT = os.path.join(BASE, "data", "extra", "candidates.json")
EXIST = os.path.join(BASE, "dataset", "questions.json")

KEEP = ("单选题", "填空题")
FIG = re.compile(r"如图|图中|图示|下表|表格|如下表|如表|统计图|频数分布|折线图|扇形图|条形图|如图中|网格中")
BAD = re.compile(r"×s|\\prime|\\perp|\\dfrac|\\leqslant|\\qquad|undefined")

SYMBOLS = [
    (r"\\left", ""), (r"\\right", ""),
    (r"\\cdot", "×"), (r"\\times", "×"), (r"\\div", "÷"),
    (r"\\circ", "°"), (r"\\pi", "π"), (r"\\angle", "∠"),
    (r"\\triangle", "△"), (r"\\odot", "⊙"), (r"\\parallel", "∥"),
    (r"\\perp", "⊥"), (r"\\prime", "′"), (r"\\sim", "∽"), (r"\\cong", "≌"),
    (r"\\sin", "sin"), (r"\\cos", "cos"), (r"\\tan", "tan"),
    (r"\\leq|\\le", "≤"), (r"\\geq|\\ge", "≥"), (r"\\neq|\\ne", "≠"),
    (r"\\pm", "±"), (r"\\%", "%"), (r"\\because", "∵"), (r"\\therefore", "∴"),
    (r"\\qquad", " "), (r"\\quad", " "), (r"\\,", ""), (r"\\;", ""),
]


def conv(s):
    for _ in range(4):
        prev = s
        s = re.sub(r"\\sqrt\{([^{}]*)\}", r"√(\1)", s)
        s = re.sub(r"\\frac\{([^{}]*)\}\{([^{}]*)\}", r"(\1)/(\2)", s)
        s = re.sub(r"\\(?:text|mathrm|mathbf|operatorname)\{([^{}]*)\}", r"\1", s)
        if s == prev:
            break
    for pat, rep in SYMBOLS:
        s = re.sub(pat, rep, s)
    s = re.sub(r"\((\d+)\)/\((\d+)\)", r"\1/\2", s)
    s = re.sub(r"\^\{([^{}]*)\}", r"^\1", s)
    s = re.sub(r"_\{([^{}]*)\}", r"_\1", s)
    s = s.replace("^°", "°").replace("^′", "′")
    s = re.sub(r"\^2(?![0-9])", "²", s)
    s = re.sub(r"\^3(?![0-9])", "³", s)
    s = re.sub(r"\s+", "", s)
    return s


def clean(s):
    s = s.replace("\u00a0", " ").replace("\u3000", " ")
    s = re.sub(r"\$([^$]*)\$", lambda m: conv(m.group(1)), s)
    s = conv(s)
    s = s.replace("\\(", "").replace("\\)", "")
    return re.sub(r"[ \t]+", " ", s).strip()


def parse(html):
    soup = BeautifulSoup(html, "html.parser")
    out = []
    for block in soup.select("div.paper_block"):
        hdr = block.select_one("div.paper_header")
        qtype = hdr.get_text(strip=True) if hdr else ""
        for box in block.select("div.paper_body div.view_ques"):
            for a in box.select("div.answer"):
                a.decompose()
            opts = []
            for i, sp in enumerate(box.select("span.opt")):
                t = clean(sp.get_text(" ", strip=True))
                t = re.sub(r"^[A-D]\s*[.、．]\s*", "", t).strip()
                opts.append(chr(65 + i) + ". " + t)
            for sp in box.select("div.opts4, div.opts2"):
                sp.decompose()
            qt = re.sub(r"\n+", "\n", clean(box.get_text("\n", strip=True))).strip()
            if qt:
                out.append({"type": qtype, "question": qt, "options": opts})
    return out


def title(html):
    m = re.search(r"<title>([^<]*)</title>", html)
    return re.sub(r"\s+", " ", m.group(1)).strip() if m else ""


def norm(t):
    return re.sub(r"\s+", "", t).replace("（", "(").replace("）", ")")


def main():
    limit = int(sys.argv[2]) if len(sys.argv) > 2 else 60
    exist = {norm(r["question"]) for r in json.load(open(EXIST, encoding="utf-8"))}

    cands, seen = [], set()
    for fp in sorted(glob.glob(os.path.join(PAPERS, "*.html"))):
        html = open(fp, encoding="utf-8", errors="ignore").read()
        ptitle = title(html)
        pid = re.sub(r"\D", "", os.path.basename(fp))
        for i, q in enumerate(parse(html), 1):
            if q["type"] not in KEEP:
                continue
            t = q["question"]
            if FIG.search(t) or BAD.search(t) or len(t) < 8:
                continue
            if q["type"] == "单选题" and len([o for o in q["options"] if len(o) > 3]) != 4:
                continue
            k = norm(t)
            if k in seen or k in exist:
                continue
            seen.add(k)
            cands.append({
                "pid": f"K{pid}-{i}",
                "paper_id": pid,
                "paper_title": ptitle,
                "type": q["type"],
                "question": t,
                "options": q["options"],
            })
            if len(cands) >= limit:
                break
        if len(cands) >= limit:
            break

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump(cands, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(f"候选：{len(cands)} 题 -> {OUT}")
    for c in cands:
        print(f"\n[{c['pid']}] ({c['type']})  {c['paper_title'][:28]}")
        print("  " + c["question"])
        if c["options"]:
            print("  " + " | ".join(c["options"]))


if __name__ == "__main__":
    main()
